"""Kiem tra CSV va bao ve cac bo du lieu da luu (CPU/CUDA)."""
import csv
import hashlib
import io
import json
import math
import re
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


INTEGRATE = ("label,method,func,n,tol,k,threads,sched,chunk,cutoff,rep,"
             "t_init_s,t_compute_s,t_total_s,value,abs_err,rel_err,evals,imbalance")
DOT = "label,mode,data,n,threads,rep,t_init_s,t_compute_s,t_total_s,value,ref,rel_err"
HEADERS = {
    "integrate": INTEGRATE.split(","),
    "integrate_cuda": INTEGRATE.split(","),
    "dot": DOT.split(","),
    "dot_cuda": DOT.replace("t_init_s,", "t_init_s,t_copy_s,").split(","),
}


def validate_output(stdout, exe_name, label, args, reps):
    """Kiem tra dung schema, dung cau hinh va du R dong rep=0..R-1."""
    header = HEADERS[exe_name]
    records = list(csv.reader(io.StringIO(stdout), strict=True))
    if not records or records[0] != header:
        raise ValueError("CSV header khong dung")
    rows = records[1:]
    if len(rows) != reps:
        raise ValueError(f"can {reps} dong do, nhan {len(rows)}")
    options = dict(zip(args[::2], args[1::2]))
    expected = {"label": label}
    if exe_name.startswith("integrate"):
        method = options["--method"]
        uniform = method.startswith(("trap", "simpson"))
        seq = method.endswith("_seq")
        expected.update(method=method, func=options["--func"],
                        n=int(options["--n"]) if uniform else 0,
                        tol=0 if uniform else float(options["--tol"]),
                        k=0 if uniform else (1 if method == "adapt_task" else int(options["--k"])))
        sched = ("-" if seq or exe_name.endswith("_cuda") or method in
                 ("adapt_task", "adapt_worklist") else options.get("--sched", "static"))
        expected.update(sched=sched, chunk=0 if sched == "-" else int(options.get("--chunk", 0)),
                        cutoff=int(options["--cutoff"]) if method == "adapt_task" else 0)
    else:
        mode = options["--mode"]
        seq = mode == "seq"
        expected.update(mode=mode, data=options.get("--data", "int"), n=int(options["--n"]))
    expected["threads"] = 1 if seq else int(options.get("--block", options.get("--threads", 1)))

    for rep, row in enumerate(rows):
        if len(row) != len(header):
            raise ValueError(f"rep={rep}: so cot CSV khong dung")
        values = dict(zip(header, row))
        if int(values["rep"]) != rep:
            raise ValueError(f"rep={rep}: chi so rep sai hoac trung")
        for key, value in expected.items():
            actual = values[key]
            if isinstance(value, (int, float)):
                # tol duoc chuong trinh in bang %.3e; cac preset hien tai bieu dien duoc.
                actual = float(actual) if key == "tol" else int(actual)
            if actual != value:
                raise ValueError(f"rep={rep}: {key}={actual}, mong doi {value}")
        for key in ("value", "ref", "t_compute_s", "t_init_s", "t_total_s",
                    "t_copy_s", "abs_err", "rel_err"):
            if key not in values:
                continue
            number = float(values[key])
            if not math.isfinite(number):
                raise ValueError(f"rep={rep}: {key} khong huu han")
            if key == "t_compute_s" and number <= 0:
                raise ValueError(f"rep={rep}: t_compute_s phai > 0")
            if key not in ("value", "ref") and number < 0:
                raise ValueError(f"rep={rep}: {key} am")
        if "evals" in values and int(values["evals"]) <= 0:
            raise ValueError(f"rep={rep}: evals khong hop le")
        if "imbalance" in values:
            imbalance = float(values["imbalance"])
            if not (math.isnan(imbalance) or math.isfinite(imbalance) and imbalance >= 0):
                raise ValueError(f"rep={rep}: imbalance khong hop le")
    return rows


def csv_hash(path):
    # Git co the chuyen LF <-> CRLF khi checkout tren Windows.
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def file_record(path, configurations, rows):
    return {"configurations": configurations, "rows": rows,
            "sha256": csv_hash(path)}


def check_tag(tag):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", tag):
        raise ValueError("tag chi duoc gom chu, so, '_' va '-'")


@contextmanager
def campaign(results, tag, info):
    """Chi cong bo CSV sau khi moi cau hinh cua ca chien dich thanh cong."""
    check_tag(tag)
    results.mkdir(exist_ok=True, parents=True)
    lock = results / f".{tag}.lock"
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError(f"tag {tag} dang duoc su dung (hoac lock con sot)") from None
    try:
        names = [f"env_{tag}.json", f"raw_integrate_{tag}.csv", f"raw_dot_{tag}.csv",
                 f"summary_integrate_{tag}.csv", f"summary_dot_{tag}.csv",
                 f"compare_cuda_{tag}.csv", f"figures_{tag}"]
        existing = [name for name in names if (results / name).exists()]
        if existing:
            raise ValueError("tag da ton tai; hay chon --tag moi: " + ", ".join(existing))
        with TemporaryDirectory(prefix=f".{tag}-", dir=results) as tmp:
            stage = Path(tmp)
            manifest = {}
            try:
                yield stage, manifest
                if not manifest:
                    raise ValueError("chien dich khong co du lieu")
                info["validation"] = {"version": 1, "files": manifest}
                env_name = f"env_{tag}.json"
                (stage / env_name).write_text(json.dumps(info, ensure_ascii=False, indent=2),
                                              encoding="utf-8")
                # Manifest truoc CSV: analyzer se tu choi neu publish bi gian doan.
                for name in [env_name, *manifest]:
                    if (results / name).exists():
                        raise ValueError(f"khong ghi de {name}")
                    (stage / name).rename(results / name)
            except Exception as exc:
                log = results / f"run_failed_{tag}.log"
                with log.open("a", encoding="utf-8") as fh:
                    fh.write(f"{info.get('timestamp', '')}: {exc}\n")
                raise
    finally:
        lock.rmdir()


def verify_campaign(results, tag):
    """Chan phan tich CSV moi neu thieu tep/bi sua; CSV cu van doc duoc."""
    check_tag(tag)
    path = results / f"env_{tag}.json"
    info = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    validation = info.get("validation")
    if validation is None:
        print(f"CANH BAO: tag {tag} khong co manifest kiem tra (du lieu cu); "
              "chua xac minh du cau hinh.", file=sys.stderr)
        return
    if validation["version"] != 1:
        raise ValueError("phien ban manifest khong ho tro")
    files = validation["files"]
    available = {name for name in (f"raw_integrate_{tag}.csv", f"raw_dot_{tag}.csv")
                 if (results / name).exists()}
    if not files or available != set(files):
        raise ValueError(f"tag {tag}: thieu hoac thua tep CSV so voi manifest")
    for name, record in files.items():
        raw = results / name
        if csv_hash(raw) != record["sha256"]:
            raise ValueError(f"{name}: SHA-256 khong khop manifest")
        with raw.open(encoding="utf-8", newline="") as fh:
            count = sum(1 for _ in csv.reader(fh)) - 1
        if count != record["rows"]:
            raise ValueError(f"{name}: so dong khong khop manifest")
