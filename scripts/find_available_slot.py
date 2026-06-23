#!/usr/bin/env python3
import sys
import json
import subprocess
import argparse
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
UTC = timezone.utc

def run_gsk(args):
    cmd = ['gsk', 'outlook_calendar'] + args
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return json.loads(result.stdout)
    except:
        return None

def parse_utc_to_jst(dt_str):
    # Parse Outlook's UTC datetime string
    # Format: '2026-06-23T00:30:00.0000000' (UTC, no offset in string)
    for fmt in ['%Y-%m-%dT%H:%M:%S.%f', '%Y-%m-%dT%H:%M:%S']:
        try:
            dt = datetime.strptime(dt_str[:26], fmt)
            return dt.replace(tzinfo=UTC).astimezone(JST)
        except:
            pass
    return None

def to_iso_jst(dt):
    # Convert to JST ISO string
    return dt.strftime('%Y-%m-%dT%H:%M:%S+09:00')

def get_busy_blocks(events):
    blocks = []
    for ev in events:
        start = parse_utc_to_jst(ev.get('start', {}).get('dateTime', ''))
        end = parse_utc_to_jst(ev.get('end', {}).get('dateTime', ''))
        if start and end:
            blocks.append((start, end))
    blocks.sort()
    return blocks

def merge_blocks(blocks):
    if not blocks:
        return []
    merged = [blocks[0]]
    for b in blocks[1:]:
        if b[0] <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b[1]))
        else:
            merged.append(b)
    return merged

def find_slots(blocks, start_dt, end_dt, duration_minutes):
    slots = []
    window_start = start_dt
    step = timedelta(minutes=30)
    while window_start + timedelta(minutes=duration_minutes) <= end_dt:
        window_end = window_start + timedelta(minutes=duration_minutes)
        conflict = False
        for b_start, b_end in blocks:
            if not (window_end <= b_start or window_start >= b_end):
                conflict = True
                break
        if not conflict:
            slots.append((window_start, window_end))
        window_start += step
    return slots

def fmt(dt):
    return dt.strftime('%m/%d %H:%M')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--attendees', required=True)
    parser.add_argument('--start', required=True)
    parser.add_argument('--end', required=True)
    parser.add_argument('--duration', type=int, default=60)
    args = parser.parse_args()

    attendees = [a.strip() for a in args.attendees.split(',') if a.strip()]

    # Parse search window as JST
    def parse_jst(s):
        for fmt in ['%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%d %H:%M', '%Y-%m-%d']:
            try:
                dt = datetime.strptime(s, fmt)
                if not dt.tzinfo:
                    dt = dt.replace(tzinfo=JST)
                return dt
            except:
                pass
        return None

    start_dt = parse_jst(args.start)
    end_dt = parse_jst(args.end)

    if not start_dt or not end_dt:
        print('ERROR: Invalid date format. Use YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS')
        return 1

    print('--- 空き時間検索 ---')
    print('参加者: ' + ', '.join(attendees))
    print('検索期間: ' + fmt(start_dt) + ' - ' + fmt(end_dt))
    print('所需時間: ' + str(args.duration) + '分')
    print()

    all_blocks = []
    for email in attendees:
        print('[' + email + ']')
        res = run_gsk(['list', '--time_min', to_iso_jst(start_dt), '--time_max', to_iso_jst(end_dt), '--from_account', email])
        events = res.get('data', {}).get('events', []) if res else []
        blocks = get_busy_blocks(events)
        merged = merge_blocks(blocks)
        all_blocks.extend(merged)
        print('  予定: ' + str(len(events)) + '件中 ' + str(len(merged)) + '件busy')
        for b in merged:
            print('  BUSY: ' + fmt(b[0]) + '-' + fmt(b[1]))

    merged_all = merge_blocks(all_blocks)
    slots = find_slots(merged_all, start_dt, end_dt, args.duration)

    print()
    if not slots:
        print('RESULT: 空き時間なし')
        return 1

    print('RESULT: ' + str(len(slots)) + '件の空き時間を発見')
    for i, (s, e) in enumerate(slots[:10], 1):
        print('  ' + str(i) + '. ' + fmt(s) + '-' + fmt(e))
    if len(slots) > 10:
        print('  ... 他' + str(len(slots) - 10) + '件')
    return 0

if __name__ == '__main__':
    sys.exit(main())