"""Query OSV for exact external PyPI packages in the committed lockfile."""
import json
from pathlib import Path
import tomllib
from urllib.request import Request, urlopen

OSV_URL = "https://api.osv.dev/v1/querybatch"


def locked_packages(lock):
    packages = []
    for package in lock["package"]:
        source = package["source"]
        if "registry" in source:
            if source["registry"] != "https://pypi.org/simple":
                raise ValueError("Unexpected package registry")
            packages.append((package["name"], package["version"]))
        elif source != {"virtual": "."}:
            raise ValueError("Unrecognized non-registry package")
    if not packages or len(set(packages)) != len(packages):
        raise ValueError("Empty or duplicate package inventory")
    return sorted(packages)


def query_payload(packages):
    return {"queries": [{"package": {"ecosystem": "PyPI", "name": name},
                         "version": version} for name, version in packages]}


def summarize(packages, response):
    results = response["results"]
    if not isinstance(results, list) or len(results) != len(packages):
        raise ValueError("OSV response count mismatch")
    report = []
    for (name, version), result in zip(packages, results):
        if not isinstance(result, dict) or result.get("next_page_token"):
            raise ValueError("Unexpected or paginated OSV response")
        vulnerabilities = result.get("vulns", [])
        if not isinstance(vulnerabilities, list):
            raise ValueError("Invalid OSV vulnerability list")
        ids = sorted({item["id"] for item in vulnerabilities})
        if any(not isinstance(i, str) or not i for i in ids):
            raise ValueError("Invalid advisory ID")
        report.append({"name": name, "version": version, "advisory_ids": ids})
    return report


def main():
    packages = locked_packages(tomllib.loads(Path("uv.lock").read_text(encoding="utf-8")))
    request = Request(OSV_URL, data=json.dumps(query_payload(packages)).encode(),
                      headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=30) as response:
        report = summarize(packages, json.load(response))
    print(json.dumps({"source": OSV_URL, "packages": report}, sort_keys=True))
    return int(any(item["advisory_ids"] for item in report))


if __name__ == "__main__":
    raise SystemExit(main())
