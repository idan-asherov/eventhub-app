#!/usr/bin/env python3
"""Back up MongoDB to S3 and keep only the newest KEEP backups.

Environment variables:
  DUMP_CMD       command that writes a gzip archive to stdout (required)
  BACKUP_BUCKET  target S3 bucket (required)
  KEEP           how many backups to keep, default 7
AWS credentials come from the standard boto3 chain (env or AWS_PROFILE).
"""
import os
import shlex
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

PREFIX = "eventhub-"
SUFFIX = ".archive.gz"


def backup_name(now=None):
    now = now or datetime.now(timezone.utc)
    return f"{PREFIX}{now:%Y%m%d-%H%M%S}{SUFFIX}"


def select_old(names, keep):
    """Return the backups to delete: everything except the newest keep."""
    backups = sorted(
        n for n in names if n.startswith(PREFIX) and n.endswith(SUFFIX)
    )
    return backups[:-keep]


def dump_to_file(cmd, path):
    with open(path, "wb") as out:
        subprocess.run(shlex.split(cmd), stdout=out, check=True)


def require_env(name):
    value = os.environ.get(name)
    if not value:
        sys.exit(f"Missing required environment variable: {name}")
    return value


def main():
    bucket = require_env("BACKUP_BUCKET")
    dump_cmd = require_env("DUMP_CMD")
    keep = int(os.environ.get("KEEP", "7"))
    if keep < 1:
        sys.exit("KEEP must be at least 1")

    import boto3

    s3 = boto3.client("s3")
    name = backup_name()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, name)
        dump_to_file(dump_cmd, path)
        size = os.path.getsize(path)
        if size == 0:
            sys.exit("Dump is empty, nothing uploaded")
        s3.upload_file(path, bucket, name)
    print(f"Uploaded {name} ({size} bytes) to s3://{bucket}")

    paginator = s3.get_paginator("list_objects_v2")
    names = [
        obj["Key"]
        for page in paginator.paginate(Bucket=bucket)
        for obj in page.get("Contents", [])
    ]
    for old in select_old(names, keep):
        s3.delete_object(Bucket=bucket, Key=old)
        print(f"Deleted old backup {old}")


if __name__ == "__main__":
    main()
