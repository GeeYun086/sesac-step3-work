"""Codex에는 기준 사진과 허용된 장면만 전달합니다."""

import json
import os
import re
import secrets
import shutil
import signal
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from app.core.config import PHOTO_DIR, PHOTO_TIMEOUT, PROFILE_DIR

# 팬의 원문이나 모델이 만든 자유 형식 명령은 CLI 입력에 넣지 않습니다.
LOCATIONS = ("연습실", "무대", "라디오 방송국", "녹음실", "공원", "카페", "해변", "스튜디오")
ACTIONS = ("일렉기타 연주", "노래하기", "춤 연습", "라디오 진행", "산책", "손 흔들기", "셀카", "미소 짓기")


def generate(idol: dict, location: str, action: str) -> str:
    if location not in LOCATIONS or action not in ACTIONS:
        raise ValueError("허용되지 않은 장면")
    profile = (PROFILE_DIR / idol["image"]).resolve(strict=True)
    if profile.parent != PROFILE_DIR.resolve() or profile.suffix != ".png":
        raise ValueError("기준 사진 경로 오류")
    cli = shutil.which("codex")
    if not cli:
        raise FileNotFoundError("Codex CLI")
    prompt = (
        "이미지 생성 도구로 PNG 일러스트 한 장만 생성하세요. 파일 편집과 명령 실행 금지. "
        "첨부한 창작 아이돌과 같은 얼굴, 머리, 눈동자, 의상, 소품과 그림체를 유지하세요. "
        f"외모: {idol['look']}. 장소: {location}. 행동: {action}. "
        "자연스러운 표정과 자세, 배경 포함. 실존 인물, 노출, 성적 묘사, 글자 금지."
    )
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in {
            "PATH",
            "PATHEXT",
            "SYSTEMROOT",
            "WINDIR",
            "COMSPEC",
            "USERPROFILE",
            "HOME",
            "TEMP",
            "TMP",
            "APPDATA",
            "LOCALAPPDATA",
            "CODEX_HOME",
            "PROGRAMFILES",
        }
    }
    with TemporaryDirectory() as folder:
        command = [
            cli,
            "exec",
            "--skip-git-repo-check",
            "--ignore-user-config",
            "--sandbox",
            "read-only",
            "--disable",
            "shell_tool",
            "-C",
            folder,
            "--image",
            str(profile),
            "--json",
            "-",
        ]
        proc = subprocess.Popen(
            command,
            cwd=folder,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            start_new_session=os.name != "nt",
        )
        try:
            stdout, _ = proc.communicate(prompt, timeout=PHOTO_TIMEOUT)
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
            else:
                os.killpg(proc.pid, signal.SIGKILL)
            proc.communicate()
            raise
    events = (json.loads(line) for line in stdout.splitlines() if line.startswith("{"))
    thread = next((e["thread_id"] for e in events if e.get("type") == "thread.started"), "")
    if proc.returncode or not re.fullmatch(r"[a-fA-F0-9-]{32,40}", thread):
        raise RuntimeError("Codex 실행 실패")
    home = Path(os.getenv("CODEX_HOME", Path.home() / ".codex"))
    root = (home / "generated_images").resolve()
    directory = (root / thread).resolve()
    if directory.parent != root:
        raise ValueError("생성 경로 오류")
    images = [p for p in directory.glob("*.png") if p.resolve().parent == directory]
    if not images:
        raise FileNotFoundError("생성 이미지 없음")
    source = max(images, key=lambda p: p.stat().st_mtime)
    with Image.open(source, formats=["PNG"]) as image:
        image.verify()
    target = PHOTO_DIR / (secrets.token_hex(16) + ".png")
    shutil.copyfile(source, target)
    return target.name
