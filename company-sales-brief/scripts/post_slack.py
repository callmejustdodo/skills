"""완성된 리포트 PDF를 Slack 봇으로 메시지와 함께 올린다.

    uv run --with slack_sdk python post_slack.py --list-bots [--creds <json>]
    uv run --with slack_sdk python post_slack.py --file <pdf> --bot <봇 이름> --message-file <txt>
        [--channel <채널 ID>] [--creds <json>] [--title "<제목>"] [--dry-run]

- 봇은 이름으로 고른다. 자격 증명 파일: --creds 또는 SLACK_BOTS_CREDENTIALS, 없으면
  ~/.hermes/scenic-bots-credentials.json. 형식:
      {"bots": [{"name": "김세일즈", "home_channel_id": "C…",
                 "slack_credentials": {"SLACK_BOT_TOKEN": "xoxb-…"}}]}
  --channel이 없으면 그 봇의 home_channel_id로 보낸다. 어떤 봇이 있는지는 --list-bots로 본다
  (이름과 home 채널만 출력한다. 자격 증명 파일을 직접 열면 토큰이 화면에 찍히니 열지 말 것).
- 환경변수 봇(SLACK_BOT_TOKEN, SLACK_CHANNEL)은 --use-env를 줄 때만 쓴다.
- 본문은 --message-file로 넘긴다. 셸 따옴표 안에서 $, `, \\ 가 바뀌지 않게, 파일은 따옴표 친
  heredoc(<<'EOF')으로 쓴다. 짧고 특수문자가 없을 때만 --message를 써도 된다.
- 보내기 전에 봇 이름, 채널 이름, 채널 참여 여부를 출력한다. 봇이 채널 멤버가 아니면 보내지 않고
  멈춘다 (채널 참여는 사용자 확인 후에만). --dry-run은 여기까지만 하고 업로드하지 않는다.
- 토큰은 어디에도 출력하지 않는다.
"""
import argparse
import json
import os
import sys

DEFAULT_CREDS = os.path.expanduser("~/.hermes/scenic-bots-credentials.json")


def load_bots(creds_path=None, env=None):
    env = os.environ if env is None else env
    path = creds_path or env.get("SLACK_BOTS_CREDENTIALS") or DEFAULT_CREDS
    if not os.path.exists(path):
        sys.exit(f"봇 자격 증명 파일이 없어요: {path} (--creds 또는 SLACK_BOTS_CREDENTIALS로 지정)")
    with open(path) as f:
        return json.load(f).get("bots", [])


def resolve_target(bot=None, channel=None, creds_path=None, env=None, use_env=False):
    """(token, channel_id, bot_label)을 돌려준다. 실패하면 SystemExit."""
    env = os.environ if env is None else env
    if bot:
        bots = load_bots(creds_path, env)
        match = next((b for b in bots if b.get("name") == bot), None)
        if not match:
            names = ", ".join(b.get("name", "?") for b in bots)
            sys.exit(f"'{bot}' 봇이 없어요. 파일에 있는 봇: {names}")
        token = (match.get("slack_credentials") or {}).get("SLACK_BOT_TOKEN")
        if not token:
            sys.exit(f"'{bot}' 봇에 SLACK_BOT_TOKEN이 없어요.")
        ch = channel or match.get("home_channel_id")
        if not ch:
            sys.exit(f"'{bot}' 봇의 home_channel_id가 없어요. --channel로 지정하세요.")
        return token, ch, bot
    if not use_env:
        sys.exit("--bot으로 봇 이름을 지정하세요 (목록: --list-bots). 환경변수 봇을 쓰려면 --use-env.")
    token = env.get("SLACK_BOT_TOKEN")
    ch = channel or env.get("SLACK_CHANNEL")
    if not token or not ch:
        sys.exit("--use-env에는 SLACK_BOT_TOKEN과 SLACK_CHANNEL 환경변수가 필요해요.")
    return token, ch, "(환경변수 봇)"


def read_message(message, message_file):
    if message_file:
        with open(message_file) as f:
            text = f.read().rstrip("\n")
    else:
        text = message or ""
    if not text.strip():
        sys.exit("보낼 문구가 비어 있어요 (--message-file 또는 --message).")
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list-bots", action="store_true", help="봇 이름과 home 채널만 출력 (토큰 제외)")
    ap.add_argument("--file")
    ap.add_argument("--message-file")
    ap.add_argument("--message")
    ap.add_argument("--bot")
    ap.add_argument("--use-env", action="store_true")
    ap.add_argument("--channel")
    ap.add_argument("--creds")
    ap.add_argument("--title")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.list_bots:
        for b in load_bots(a.creds):
            print(f"{b.get('name', '?')}\thome_channel={b.get('home_channel_id', '-')}")
        return
    if not a.file or not os.path.exists(a.file):
        sys.exit(f"파일이 없어요: {a.file}")
    text = read_message(a.message, a.message_file)
    token, channel, label = resolve_target(a.bot, a.channel, a.creds, use_env=a.use_env)

    from slack_sdk import WebClient
    web = WebClient(token=token)
    me = web.auth_test()
    info = web.conversations_info(channel=channel)["channel"]
    print(json.dumps({"bot": label, "bot_user": me.get("user"), "workspace": me.get("team"),
                      "channel": info.get("name"), "channel_id": channel,
                      "is_member": info.get("is_member"), "file": os.path.basename(a.file),
                      "size_kb": os.path.getsize(a.file) // 1024, "message": text}, ensure_ascii=False))
    if not info.get("is_member"):
        sys.exit("봇이 이 채널 멤버가 아니라서 보내지 않았어요. 채널에 초대할지 사용자에게 먼저 물어보세요.")
    if a.dry_run:
        print("dry-run: 업로드하지 않았어요.")
        return
    r = web.files_upload_v2(channel=channel, file=a.file, filename=os.path.basename(a.file),
                            title=a.title or os.path.splitext(os.path.basename(a.file))[0],
                            initial_comment=text)
    f = r["files"][0]
    print(json.dumps({"ok": r["ok"], "file_id": f["id"], "permalink": f.get("permalink")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
