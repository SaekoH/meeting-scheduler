# 会議タイプの種類と使い分け

## Teams会議（即時作成）
会議作成した瞬間Teamsリンクが自動生成され、全参加者にメールで届く。
デフォルトrecommendation。

```bash
--location 'Microsoft Teams'
```

## オンサイト会議（カンファRoom予約）
物理的な会议室を使う場合。
別途でConference Roomの空き確認が必要。

```bash
--location 'カンファ5'
```

## ハイブリッド会議
Teams会議+Lync/InPerson両対応。

## 定期的な会議（週次/月次）
`--recurrence`フラグを使用：

```bash
--recurrence 'daily'  # 毎日
--recurrence 'weekly' # 毎週
```

## その他のSchedulingオプション

| 情形 | 方法 |
|------|------|
| 30分-quickSTANDUP | duration=30, show_as=tentative |
| 1対1面談 | attendees=2, location='Microsoft Teams' |
| 外部参加者あり | attendeesに外部メールアドレスを追加（要確認） |
| 全日イベント | start_time=09:00, end_time=18:00, show_as=busy |