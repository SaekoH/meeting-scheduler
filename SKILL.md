---
name: meeting-scheduler
description: Outlookカレンダーを使用して、複数のユーザーと会議をSchedulingするSkill。「○日の○時〜○時の間で、●●さんと▲▲さんと会議を設定して」「空き時間を検索してTeams会議を作成して」「予定表をまとめて確認して」などのリクエストに使用。Outlook Calendar API（gsk outlook_calendar）とMicrosoft Graph APIを活用し、各参加成员の空き時間を自動検出してから会議を作成する。Teams会議の自動作成、议事事项目的設定、-optionalな説明文追加にも対応。Conference Roomの予約や定期的な会議のSchedulingも可能。
---

# meeting-scheduler

複数ユーザーのOutlookカレンダーから空き時間を自動検索し、Teams会議を作成します。

## 必要な情報

会議を設定するには以下の情報をユーザーに確認してください：

1. **参加者リスト** — メールアドレス（複数対応）
2. **希望日時** — ○月○日 ○時〜○時 のように特定の日時、または「今週中」「来週○旬」のような期間
3. **会議长度** — 30分/1時間/1時間半 など（未指定時は1時間）
4. **会議テーマ（任意）** — 件名として設定

## 手順

### Step 1：ユーザーのデフォルトアカウントを確認

```bash
gsk outlook_calendar list --time_min 2026-06-23T00:00:00+09:00 --time_max 2026-06-23T23:59:59+09:00
```

オーガナイザー（会議を設定する側）はこのアカウントになります。

### Step 2：参加者の空き時間を検索

参加者が複数の場合、`find_available_slot.py`スクリプトを使用します：

```bash
python3 ~/.openclaw/workspace/skills/meeting-scheduler/scripts/find_available_slot.py \\
  --attendees email1@leopalace21.com,email2@leopalace21.com \\
  --start 2026-06-25T09:00:00 \\
  --end 2026-06-26T18:00:00 \\
  --duration 60
```

参加者が2人以下の場合は、`gsk outlook_calendar list`を各メンバーに対して実行して予定を確認してください：

```bash
# 参加者Aのカレンダー
gsk outlook_calendar list --time_min <START> --time_max <END> --from_account emailA@leopalace21.com
# 参加者Bのカレンダー
gsk outlook_calendar list --time_min <START> --time_max <END> --from_account emailB@leopalace21.com
```

### Step 3：会議を作成

空き時間が確定したら、`create_meeting.py`スクリプトでTeams会議を作成します：

```bash
python3 ~/.openclaw/workspace/skills/meeting-scheduler/scripts/create_meeting.py \\
  --title 「会議テーマ」 \\
  --attendees email1@leopalace21.com,email2@leopalace21.com \\
  --start 2026-06-25T14:00:00 \\
  --end 2026-06-25T15:00:00 \\
  --organizer saeko_hikino@leopalace21.com \\
  --location 'Microsoft Teams' \\
  --description 「議事案的など」
```

または直接`gsk outlook_calendar create`を使用：

```bash
gsk outlook_calendar create \\
  --summary 「会議テーマ」 \\
  --start_time 2026-06-25T14:00:00+09:00 \\
  --end_time 2026-06-25T15:00:00+09:00 \\
  --attendees email1@leopalace21.com email2@leopalace21.com \\
  --location 'Microsoft Teams' \\
  --from_account saeko_hikino@leopalace21.com \\
  --send_notifications true \\
  --skip_confirmation true
```

### Step 4：確認

会議作成後、Microsoft Teamsから招待メールが各参加者に送信されたことを確認してください。

## 参考情報

スクリプトの詳細やカスタマイズは以下を参照してください：

- `scripts/find_available_slot.py` — 空き時間検索スクリプトの詳細
- `scripts/create_meeting.py` — 会議作成スクリプトの詳細
- `references/meeting-types.md` — 会議タイプの種類と使い分け