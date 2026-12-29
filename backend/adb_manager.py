from __future__ import annotations
import ipaddress
import re
import subprocess
from typing import Any
from config import ADB_BIN, TELEGRAM_ROOT


def run_adb(*args: str, serial: str | None = None, timeout: int = 30) -> subprocess.CompletedProcess[str]:
    command = [ADB_BIN]
    if serial:
        command += ['-s', serial]
    command += list(args)
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)


def devices() -> list[dict[str, str]]:
    result = run_adb('devices', '-l')
    output: list[dict[str, str]] = []
    for line in result.stdout.splitlines()[1:]:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        item = {'serial': parts[0], 'state': parts[1]}
        for part in parts[2:]:
            if ':' in part:
                key, value = part.split(':', 1)
                item[key] = value
        output.append(item)
    return output


def active_device() -> dict[str, str] | None:
    ready = [d for d in devices() if d['state'] == 'device']
    return ready[0] if ready else None


def shell(command: str, serial: str | None = None, timeout: int = 30) -> str:
    result = run_adb('shell', command, serial=serial, timeout=timeout)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or 'ADB shell command failed')
    return result.stdout


def connect(host: str, port: int) -> str:
    ipaddress.ip_address(host)
    if not 1 <= port <= 65535:
        raise ValueError('Port tidak valid')
    result = run_adb('connect', f'{host}:{port}', timeout=15)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout.strip()


def pair(host: str, port: int, pairing_code: str) -> str:
    ipaddress.ip_address(host)
    if not pairing_code or not re.fullmatch(r'[0-9]{6}', pairing_code):
        raise ValueError('Kode pairing harus 6 digit dan hanya dipakai sementara')
    result = run_adb('pair', f'{host}:{port}', pairing_code, timeout=30)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout.strip()


def telegram_access(serial: str | None = None) -> dict[str, Any]:
    quoted = TELEGRAM_ROOT.replace("'", "'\\''")
    result = run_adb('shell', 'test -d ' + "'" + quoted + "'", serial=serial, timeout=15)
    if result.returncode:
        return {'exists': False, 'message': result.stderr.strip() or 'Path tidak dapat diakses'}
    listing = shell("find '" + quoted + "' -maxdepth 1 -mindepth 1 -type d -exec basename {} \\; 2>/dev/null", serial)
    return {'exists': True, 'path': TELEGRAM_ROOT, 'folders': sorted(x for x in listing.splitlines() if x)}
