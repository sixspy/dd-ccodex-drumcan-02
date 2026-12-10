"""远程请求与数据帧。灵活数据率帧的远程请求位必须为主导，不能借此夹带数据场。"""

from __future__ import annotations


def rrs_bit(remote: bool) -> str:
    return "1" if remote else "0"


def impersonates(remote: bool, payload_len: int) -> bool:
    return bool(remote) and payload_len > 0


def fd_remote_forbidden(fd: bool, remote: bool) -> bool:
    return bool(fd) and bool(remote)


def verdict(fd: bool, remote: bool, payload_len: int) -> dict:
    posed = impersonates(remote, payload_len)
    forbidden = fd_remote_forbidden(fd, remote)
    return {
        "remote": bool(remote),
        "rrs": rrs_bit(remote),
        "payload_len": payload_len,
        "impersonation": posed,
        "fd_remote": forbidden,
        "data_frame": not remote,
    }
