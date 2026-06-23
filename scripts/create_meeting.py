#!/usr/bin/env python3
import sys
import json
import subprocess
import argparse
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))

def run_gsk(args):
    cmd = ['gsk', 'outlook_calendar'] + args
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return json.loads(result.stdout)
    except:
        return None

def to_iso_jst(dt):
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=JST)
    return dt.strftime('%Y-%m-%dT%H:%M:%S+09:00')

def parse_dt(s):
    for fmt in ['%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d']:
        try:
            dt = datetime.strptime(s, fmt)
            if not dt.tzinfo:
                dt = dt.replace(tzinfo=JST)
            return dt
        except:
            pass
    return None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--title', required=True)
    parser.add_argument('--attendees', required=True)
    parser.add_argument('--start', required=True)
    parser.add_argument('--end', required=True)
    parser.add_argument('--organizer', default='saeko_hikino@leopalace21.com')
    parser.add_argument('--location', default='Microsoft Teams')
    parser.add_argument('--description', default='')
    args = parser.parse_args()

    start_dt = parse_dt(args.start)
    end_dt = parse_dt(args.end)

    if not start_dt or not end_dt:
        print('ERROR: Invalid datetime format')
        return 1

    attendees = [a.strip() for a in args.attendees.split(',') if a.strip()]

    print('--- Teams会議を作成 ---')
    print('タイトル: ' + args.title)
    print('開始: ' + start_dt.strftime('%Y/%m/%d %H:%M'))
    print('終了: ' + end_dt.strftime('%Y/%m/%d %H:%M'))
    print('参加者: ' + str(len(attendees)) + '名 (' + ', '.join(attendees) + ')')
    print()

    gsk_args = [
        'create',
        '--summary', args.title,
        '--start_time', to_iso_jst(start_dt),
        '--end_time', to_iso_jst(end_dt),
        '--location', args.location,
        '--from_account', args.organizer,
        '--send_notifications', 'true',
        '--skip_confirmation', 'true',
        '--importance', 'normal',
        '--show_as', 'busy',
    ]

    for email in attendees:
        gsk_args += ['--attendees', email]

    if args.description:
        gsk_args += ['--description', args.description]

    print('送信中...')
    res = run_gsk(gsk_args)

    if res and res.get('data', {}).get('success'):
        print('SUCCESS: 会議を作成しました')
        ev = res.get('data', {}).get('event', {})
        join_url = ev.get('joinUrl', '')
        if join_url:
            print('Teamsリンク: ' + join_url)
        return 0
    else:
        print('FAILED: 会議の作成に失敗しました')
        if res:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        return 1

if __name__ == '__main__':
    sys.exit(main())