from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from pose_embed import opening_capacity_v3 as opening
from pose_embed.config import load_protocol
from pose_embed.config_v3 import ArtifactBinding
from pose_embed.protocol_v3_campaign import CapacityReceipt
from pose_embed.provenance import sha256_file


def _bind(root, name, value):
    path = root / name
    path.write_text(json.dumps(value))
    return {"relative_path": name, "sha256": sha256_file(path)}


@pytest.fixture
def capacity(tmp_path):
    from test_campaign_v3 import _capacity

    payload = _capacity()
    payload["recorded_at"] = "2026-10-10T12:00:00Z"
    payload["remaining_peak_bytes"] = 100 * opening.GIB
    payload["allocation_calendar"] = _bind(
        tmp_path,
        "calendar.json",
        {
            "schema_version": 2,
            "recorded_at": payload["recorded_at"],
            "recorded_by": "researcher",
            "access": "ordinary_queued_access",
            "reserved": False,
            "windows": [
                {
                    "resource_class": resource,
                    "starts_at": f"{day}T{hour}:00:00Z",
                    "ends_at": f"{day}T{hour + 4}:00:00Z",
                    "job_wall_limit_seconds": 7200,
                    "queue_allowance_seconds": 3600,
                    "concurrent_scientific_processes": 1,
                }
                for day in ("2026-11-01", "2026-11-30")
                for resource, hour in (("gpu", 12), ("cpu", 16))
            ],
        },
    )
    payload["researcher_availability"] = _bind(
        tmp_path,
        "availability.json",
        {
            "recorded_at": payload["recorded_at"],
            "recorded_by": "researcher",
            "source": "explicit confirmation",
            "normal_weekly_hours": 5,
            "contingency_weekly_hours": 10,
            "guaranteed_weekly_hours": {"2026-12-07": 5, "2026-12-14": 5},
        },
    )
    return CapacityReceipt.model_validate(payload)


def _resources(root):
    return {
        "job_id": "123",
        "tmpdir": "/scratch/123",
        "nslots": "4",
        "hostname": "scc-w01.bu.edu",
        "cuda_visible_devices": "2",
        "qstat_job": (
            "hard resource_list: mem_per_core=8G,gpus=1,gpu_type=L40S,h_rt=12:00:00\n"
        ),
        "qstat_xml": """<job_info><queue_info><job_list state="running">
          <JB_job_number>123</JB_job_number><state>r</state>
          <JAT_start_time>2026-11-30T07:00:00</JAT_start_time>
          <queue_name>gpu@scc-w01</queue_name><slots>4</slots>
          </job_list></queue_info></job_info>""",
        "measured_at": "2026-11-30T13:00:00Z",
        "project_quota_report": f"{root} 2000 0 1000 0\n",
        "nvidia_smi": "raw report retained",
        "system_memory": "MemAvailable: 134217728 kB\n",
        "filesystem_free_bytes": 1000 * opening.GIB,
        "gpu_count": 1,
        "gpu_name": "NVIDIA L40S",
        "gpu_free_bytes": 40 * opening.GIB,
        "gpu_total_bytes": 48 * opening.GIB,
    }


@pytest.fixture
def configured(tmp_path, monkeypatch, capacity):
    protocol = load_protocol("configs/protocol.v3.yaml")
    binding = ArtifactBinding.model_validate(
        _bind(tmp_path, "capacity.json", capacity.model_dump(mode="json"))
    )
    monkeypatch.setattr(
        opening, "resolve_scientific_paths", lambda _: SimpleNamespace(root=tmp_path)
    )
    monkeypatch.setattr(opening, "_capacity", lambda *_: (capacity, binding))
    monkeypatch.setattr(
        opening,
        "_capture_resources",
        lambda root, resources: resources.update(_resources(root)),
    )

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 11, 30, 13, tzinfo=UTC)

    monkeypatch.setattr(opening, "datetime", Clock)
    return protocol, tmp_path


def test_fresh_capacity_passes_and_archival_validation_never_measures(
    configured, monkeypatch
):
    protocol, root = configured
    binding = opening.record_opening_capacity(protocol, "a" * 64)
    receipt = json.loads((root / binding.relative_path).read_text())
    assert receipt["status"] == "passed"
    assert receipt["schema_version"] == 2
    assert receipt["calendar_summary"]["usable_evaluation_seconds_by_resource"] == {
        "cpu": 10800,
        "gpu": 3600,
    }
    assert receipt["calendar_summary"]["confirmed_delivery_hours"] == 10

    def forbidden(*args, **kwargs):
        raise AssertionError("historical validation must not probe resources")

    monkeypatch.setattr(opening, "_capture_resources", forbidden)
    monkeypatch.setattr(opening.subprocess, "check_output", forbidden)

    class LaterClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2027, 1, 1, tzinfo=UTC)

    monkeypatch.setattr(opening, "datetime", LaterClock)
    assert opening.validate_opening_capacity(protocol, binding, "a" * 64) == datetime(
        2026, 11, 30, 13, tzinfo=UTC
    )


@pytest.mark.parametrize(
    "field,value,message",
    [
        ("hostname", "other-host", "this host/slots"),
        ("nslots", "8", "this host/slots"),
        ("gpu_count", 2, "one L40S"),
        ("gpu_name", "NVIDIA A100", "one L40S"),
        ("gpu_free_bytes", 15 * opening.GIB, "GPU VRAM"),
        ("system_memory", "MemAvailable: 16777216 kB\n", "host RAM"),
        ("filesystem_free_bytes", 200 * opening.GIB, "storage reserve"),
    ],
)
def test_resource_failures_retain_attempt_without_opening(
    configured, monkeypatch, field, value, message
):
    protocol, root = configured
    resources = _resources(root) | {field: value}
    monkeypatch.setattr(
        opening, "_capture_resources", lambda _, target: target.update(resources)
    )
    for _ in range(2):
        with pytest.raises(ValueError, match=message):
            opening.record_opening_capacity(protocol, "a" * 64)
    receipts = list((root / "study-v3/operations/opening-capacity").glob("*.json"))
    assert len(receipts) == 2
    assert all(json.loads(path.read_text())["status"] == "failed" for path in receipts)
    assert not (root / "locks/dataset-opening.json").exists()
    assert not (root / protocol.test_access.opening_ledger_relative_path).exists()
    failed = ArtifactBinding(
        relative_path=str(receipts[0].relative_to(root)),
        sha256=sha256_file(receipts[0]),
    )
    with pytest.raises(ValueError, match="passed status"):
        opening.validate_opening_capacity(protocol, failed, "a" * 64)


def test_scheduler_and_quota_requests_are_replayed(tmp_path, capacity):
    resources = _resources(tmp_path)
    resources["qstat_xml"] = resources["qstat_xml"].replace("<state>r", "<state>s")
    with pytest.raises(ValueError, match="not running"):
        opening._validate_resources(tmp_path, resources, capacity)
    resources = _resources(tmp_path)
    resources["qstat_job"] = resources["qstat_job"].replace("8G", "4G")
    with pytest.raises(ValueError, match="host RAM"):
        opening._validate_resources(tmp_path, resources, capacity)
    resources = _resources(tmp_path)
    resources["project_quota_report"] = f"{tmp_path} 2000 0 1900 0\n"
    with pytest.raises(ValueError, match="storage reserve"):
        opening._validate_resources(tmp_path, resources, capacity)


def test_fresh_calendar_rejects_expired_or_fragmented_windows(tmp_path, capacity):
    for when in (
        datetime(2026, 11, 30, 15, tzinfo=UTC),
        datetime(2026, 12, 1, tzinfo=UTC),
        datetime(2026, 12, 7, 12, tzinfo=UTC),
    ):
        with pytest.raises(ValueError, match="calendar|deadline"):
            opening._calendar_capacity(tmp_path, capacity, when)
    no_delivery = capacity.model_copy(
        update={
            "researcher_work_hours": capacity.researcher_work_hours
            | {"final_analysis_delivery": 10}
        }
    )
    with pytest.raises(ValueError, match="delivery hours"):
        opening._calendar_capacity(
            tmp_path, no_delivery, datetime(2026, 11, 30, 13, tzinfo=UTC)
        )


def test_remaining_allocated_wall_time_uses_actual_start_and_slack(tmp_path, capacity):
    resources = _resources(tmp_path)
    summary = opening._validate_resources(tmp_path, resources, capacity)
    assert summary["remaining_job_wall_seconds"] == 11 * 3600
    resources["qstat_job"] = resources["qstat_job"].replace("12:00:00", "43200")
    resources["qstat_xml"] = resources["qstat_xml"].replace(
        "2026-11-30T07:00:00", "2026-11-30T12:00:00+00:00"
    )
    assert opening._validate_resources(tmp_path, resources, capacity) == summary
    resources["qstat_job"] = resources["qstat_job"].replace("43200", "3674")
    with pytest.raises(ValueError, match="remaining scheduler wall time"):
        opening._validate_resources(tmp_path, resources, capacity)
    resources["qstat_job"] = resources["qstat_job"].replace("3674", "3675")
    assert (
        opening._validate_resources(tmp_path, resources, capacity)[
            "remaining_job_wall_seconds"
        ]
        == 75
    )


def _delayed_running_capacity(root, capacity):
    payload = capacity.model_dump(mode="json")
    payload["maximum_job_seconds_by_resource"]["gpu"] = 7200
    payload["remaining_evaluation_seconds_by_resource"]["gpu"] = 7200
    calendar = json.loads((root / "calendar.json").read_text())
    calendar["windows"][-2]["job_wall_limit_seconds"] = 10800
    payload["allocation_calendar"] = _bind(root, "calendar.json", calendar)
    resources = _resources(root)
    resources["qstat_xml"] = resources["qstat_xml"].replace(
        "2026-11-30T07:00:00", "2026-11-30T08:00:00"
    )
    resources["qstat_job"] = resources["qstat_job"].replace("12:00:00", "03:00:00")
    return CapacityReceipt.model_validate(payload), resources


def test_running_allocation_does_not_pay_its_elapsed_queue_twice(tmp_path, capacity):
    capacity, resources = _delayed_running_capacity(tmp_path, capacity)
    now = datetime(2026, 11, 30, 13, tzinfo=UTC)
    with pytest.raises(ValueError, match="calendar"):
        opening._calendar_capacity(tmp_path, capacity, now)
    allocation = opening._validate_resources(tmp_path, resources, capacity)
    summary = opening._calendar_capacity(tmp_path, capacity, now, allocation=allocation)
    assert summary["usable_evaluation_seconds_by_resource"]["gpu"] == 10800
    assert summary["required_evaluation_seconds_by_resource"]["gpu"] == 9000


@pytest.mark.parametrize("recording_delay", [1801, 3601])
def test_running_calendar_still_requires_the_complete_job(
    tmp_path, capacity, recording_delay
):
    capacity, resources = _delayed_running_capacity(tmp_path, capacity)
    allocation = opening._validate_resources(tmp_path, resources, capacity)
    now = datetime(2026, 11, 30, 13, tzinfo=UTC) + timedelta(seconds=recording_delay)
    with pytest.raises(ValueError, match="calendar"):
        opening._calendar_capacity(tmp_path, capacity, now, allocation=allocation)


def test_running_credit_is_capped_by_remaining_wall_time(tmp_path, capacity):
    capacity, resources = _delayed_running_capacity(tmp_path, capacity)
    resources["qstat_xml"] = resources["qstat_xml"].replace(
        "2026-11-30T08:00:00", "2026-11-30T07:30:00"
    )
    allocation = opening._validate_resources(tmp_path, resources, capacity)
    assert allocation["remaining_job_wall_seconds"] == 9000
    with pytest.raises(ValueError, match="calendar"):
        opening._calendar_capacity(
            tmp_path,
            capacity,
            datetime(2026, 11, 30, 13, 0, 1, tzinfo=UTC),
            allocation=allocation,
        )


def test_running_credit_does_not_extend_the_declared_job_limit(tmp_path, capacity):
    allocation = opening._validate_resources(tmp_path, _resources(tmp_path), capacity)
    assert allocation["remaining_job_wall_seconds"] == 11 * 3600
    summary = opening._calendar_capacity(
        tmp_path,
        capacity,
        datetime(2026, 11, 30, 13, tzinfo=UTC),
        allocation=allocation,
    )
    # The calendar allows two hours; one has elapsed despite the 12h request.
    assert summary["usable_evaluation_seconds_by_resource"]["gpu"] == 3600


def test_running_credit_requires_start_inside_the_same_window(tmp_path, capacity):
    capacity, resources = _delayed_running_capacity(tmp_path, capacity)
    resources["qstat_xml"] = resources["qstat_xml"].replace(
        "2026-11-30T08:00:00", "2026-11-30T06:59:00"
    )
    resources["qstat_job"] = resources["qstat_job"].replace("03:00:00", "12:00:00")
    allocation = opening._validate_resources(tmp_path, resources, capacity)
    with pytest.raises(ValueError, match="calendar"):
        opening._calendar_capacity(
            tmp_path,
            capacity,
            datetime(2026, 11, 30, 13, tzinfo=UTC),
            allocation=allocation,
        )


def test_running_credit_preserves_future_queue_allowances(tmp_path, capacity):
    capacity, resources = _delayed_running_capacity(tmp_path, capacity)
    calendar = json.loads((tmp_path / "calendar.json").read_text())
    future = calendar["windows"][-2] | {
        "starts_at": "2026-12-01T12:00:00Z",
        "ends_at": "2026-12-01T16:00:00Z",
    }
    calendar["windows"].append(future)
    capacity = capacity.model_copy(
        update={
            "allocation_calendar": ArtifactBinding.model_validate(
                _bind(tmp_path, "calendar.json", calendar)
            )
        }
    )
    allocation = opening._validate_resources(tmp_path, resources, capacity)
    summary = opening._calendar_capacity(
        tmp_path,
        capacity,
        datetime(2026, 11, 30, 13, tzinfo=UTC),
        allocation=allocation,
    )
    assert summary["usable_evaluation_seconds_by_resource"]["gpu"] == 2 * 10800


def test_archival_replay_recomputes_running_credit_from_retained_resources(
    configured, capacity, monkeypatch
):
    protocol, root = configured
    capacity, resources = _delayed_running_capacity(root, capacity)
    capacity_binding = ArtifactBinding.model_validate(
        _bind(root, "capacity.json", capacity.model_dump(mode="json"))
    )
    monkeypatch.setattr(opening, "_capacity", lambda *_: (capacity, capacity_binding))
    monkeypatch.setattr(
        opening, "_capture_resources", lambda _, target: target.update(resources)
    )
    binding = opening.record_opening_capacity(protocol, "a" * 64)

    def forbidden(*args, **kwargs):
        raise AssertionError("archival replay must not read live resources")

    monkeypatch.setattr(opening, "_capture_resources", forbidden)
    monkeypatch.setattr(opening.subprocess, "check_output", forbidden)
    assert opening.validate_opening_capacity(protocol, binding, "a" * 64) == datetime(
        2026, 11, 30, 13, tzinfo=UTC
    )
    path = root / binding.relative_path
    receipt = json.loads(path.read_text())
    receipt["resource_summary"]["remaining_job_wall_seconds"] += 1
    path.write_text(json.dumps(receipt))
    changed = ArtifactBinding(
        relative_path=binding.relative_path, sha256=sha256_file(path)
    )
    with pytest.raises(ValueError, match="summary differs"):
        opening.validate_opening_capacity(protocol, changed, "a" * 64)


def _long_cpu_report(tmp_path, capacity):
    payload = capacity.model_dump(mode="json")
    payload["maximum_job_seconds_by_resource"]["cpu"] = 60 * 3600
    payload["remaining_evaluation_seconds_by_resource"]["cpu"] = 60 * 3600
    calendar = json.loads((tmp_path / "calendar.json").read_text())
    report_window = calendar["windows"][-1]
    assert report_window["resource_class"] == "cpu"
    report_window["ends_at"] = "2026-12-04T16:00:00Z"
    report_window["job_wall_limit_seconds"] = 96 * 3600
    payload["allocation_calendar"] = _bind(tmp_path, "calendar.json", calendar)
    return CapacityReceipt.model_validate(payload)


def test_cpu_report_budget_is_preserved_without_inflating_gpu_opening(
    tmp_path, capacity
):
    capacity = _long_cpu_report(tmp_path, capacity)
    resources = opening._validate_resources(tmp_path, _resources(tmp_path), capacity)
    assert resources["resource_class"] == "gpu"
    assert resources["required_job_wall_seconds"] == 75
    summary = opening._calendar_capacity(
        tmp_path, capacity, datetime(2026, 11, 30, 13, tzinfo=UTC)
    )
    assert summary["required_evaluation_seconds_by_resource"] == {
        "cpu": 75 * 3600,
        "gpu": 75,
    }
    assert summary["usable_evaluation_seconds_by_resource"] == {
        "cpu": 95 * 3600,
        "gpu": 7200,
    }


@pytest.mark.parametrize("resource", ["cpu", "gpu"])
def test_opening_cannot_borrow_the_other_resource_budget(tmp_path, capacity, resource):
    capacity = _long_cpu_report(tmp_path, capacity)
    payload = capacity.model_dump(mode="json")
    # GPU excess could fit in spare CPU time, but never in its own window.
    payload["remaining_evaluation_seconds_by_resource"][resource] = (
        80 * 3600 if resource == "cpu" else 7200
    )
    with pytest.raises(ValueError, match="calendar"):
        opening._calendar_capacity(
            tmp_path,
            CapacityReceipt.model_validate(payload),
            datetime(2026, 11, 30, 13, tzinfo=UTC),
        )


def test_opening_cannot_move_cpu_report_compute_after_december_6(tmp_path, capacity):
    capacity = _long_cpu_report(tmp_path, capacity)
    calendar = json.loads((tmp_path / "calendar.json").read_text())
    calendar["windows"][-1]["starts_at"] = "2026-12-07T00:00:00Z"
    calendar["windows"][-1]["ends_at"] = "2026-12-11T00:00:00Z"
    payload = capacity.model_dump(mode="json")
    payload["allocation_calendar"] = _bind(tmp_path, "calendar.json", calendar)
    with pytest.raises(ValueError, match="calendar"):
        opening._calendar_capacity(
            tmp_path,
            CapacityReceipt.model_validate(payload),
            datetime(2026, 11, 30, 13, tzinfo=UTC),
        )


def test_opening_preserves_whole_gpu_job_including_cpu_work(tmp_path, capacity):
    payload = capacity.model_dump(mode="json")
    payload["maximum_job_seconds_by_resource"]["gpu"] = 40000
    with pytest.raises(ValueError, match="remaining scheduler wall time"):
        opening._validate_resources(
            tmp_path, _resources(tmp_path), CapacityReceipt.model_validate(payload)
        )


def test_archival_capacity_rejects_changed_hash_and_identity(configured):
    protocol, root = configured
    binding = opening.record_opening_capacity(protocol, "a" * 64)
    with pytest.raises(ValueError, match="identity"):
        opening.validate_opening_capacity(protocol, binding, "b" * 64)
    path = root / binding.relative_path
    payload = json.loads(path.read_text())
    payload["resources"]["gpu_free_bytes"] = 1
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="hash mismatch"):
        opening.validate_opening_capacity(protocol, binding, "a" * 64)
    tampered = ArtifactBinding(
        relative_path=binding.relative_path, sha256=sha256_file(path)
    )
    with pytest.raises(ValueError, match="GPU VRAM"):
        opening.validate_opening_capacity(protocol, tampered, "a" * 64)


def test_archival_opening_receipt_requires_new_schema(configured):
    protocol, root = configured
    binding = opening.record_opening_capacity(protocol, "a" * 64)
    path = root / binding.relative_path
    payload = json.loads(path.read_text())
    payload["schema_version"] = 1
    path.write_text(json.dumps(payload))
    binding = ArtifactBinding(
        relative_path=binding.relative_path, sha256=sha256_file(path)
    )
    with pytest.raises(ValueError, match="identity"):
        opening.validate_opening_capacity(protocol, binding, "a" * 64)


def test_capture_rejects_login_node_before_running_commands(tmp_path, monkeypatch):
    monkeypatch.delenv("JOB_ID", raising=False)
    resources = {}
    with pytest.raises(ValueError, match="scheduler allocation"):
        opening._capture_resources(tmp_path, resources)
    assert resources["job_id"] == ""
    assert "qstat_job" not in resources


def test_adr0014_opening_checks_post_compute_delivery_window(tmp_path, capacity):
    payload = capacity.model_dump(mode="json")
    payload["recorded_at"] = "2026-12-12T18:00:00Z"
    payload["final_lock_date"] = "2026-12-14"
    payload["novel_completion_date"] = "2026-12-26"
    payload["allocation_calendar"] = _bind(
        tmp_path,
        "calendar-dec.json",
        {
            "schema_version": 2,
            "recorded_at": payload["recorded_at"],
            "recorded_by": "researcher",
            "access": "ordinary_queued_access",
            "reserved": False,
            "windows": [
                {
                    "resource_class": "gpu",
                    "starts_at": f"2026-12-{day}T00:00:00-05:00",
                    "ends_at": f"2026-12-{day}T12:00:00-05:00",
                    "job_wall_limit_seconds": 7200,
                    "queue_allowance_seconds": 3600,
                    "concurrent_scientific_processes": 1,
                }
                for day in (15, 17, 19, 21)
            ]
            + [
                {
                    "resource_class": "cpu",
                    "starts_at": "2026-12-23T00:00:00-05:00",
                    "ends_at": "2026-12-23T12:00:00-05:00",
                    "job_wall_limit_seconds": 7200,
                    "queue_allowance_seconds": 3600,
                    "concurrent_scientific_processes": 1,
                }
            ],
        },
    )
    hours = {
        "recorded_at": payload["recorded_at"],
        "recorded_by": "researcher",
        "source": "explicit confirmation",
        "normal_weekly_hours": 5,
        "contingency_weekly_hours": 10,
        "guaranteed_weekly_hours": {
            "2026-12-28": 5,
            "2027-01-04": 5,
        },
    }
    payload["researcher_availability"] = _bind(tmp_path, "hours-dec.json", hours)
    summary = opening._calendar_capacity(
        tmp_path,
        CapacityReceipt.model_validate(payload),
        datetime(2026, 12, 15, 6, tzinfo=UTC),
    )
    assert summary["confirmed_delivery_hours"] == 10
    hours["guaranteed_weekly_hours"] = {"2026-12-14": 5, "2026-12-21": 5}
    payload["researcher_availability"] = _bind(tmp_path, "hours-early.json", hours)
    with pytest.raises(ValueError, match="delivery hours"):
        opening._calendar_capacity(
            tmp_path,
            CapacityReceipt.model_validate(payload),
            datetime(2026, 12, 15, 6, tzinfo=UTC),
        )
