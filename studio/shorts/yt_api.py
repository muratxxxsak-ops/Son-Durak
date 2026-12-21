#!/usr/bin/env python3
"""Neuron Snack · direct YouTube API client (Windsor alternative, 21 Dec 2026).

Standard library only. Reads credentials from environment variables, set in
Project settings by the channel owner (never commit them):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN

Until the Google API audit is approved, every upload is locked PRIVATE by
YouTube. Keep the Windsor path for public uploads until then (GROWTH.md).

Usage:
  python3 yt_api.py check                       # token + channel info
  python3 yt_api.py upload specs/s034.json [--file out/s034.mp4] [--privacy private]
  python3 yt_api.py thumb VIDEO_ID image.png
  python3 yt_api.py comments [--days 3]         # top-level comments as JSON lines
  python3 yt_api.py reply COMMENT_ID "text"
  python3 yt_api.py stats [--days 28]           # per-video analytics as JSON
"""
import argparse, datetime as dt, json, mimetypes, os, sys, urllib.error, urllib.parse, urllib.request

API = 'https://www.googleapis.com/youtube/v3'
UPLOAD = 'https://www.googleapis.com/upload/youtube/v3'
ANALYTICS = 'https://youtubeanalytics.googleapis.com/v2/reports'
HERE = os.path.dirname(os.path.abspath(__file__))


def _req(method, url, data=None, headers=None, raw=False):
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body = r.read()
            return (r, body) if raw else (json.loads(body) if body else {})
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code} {method} {url.split("?")[0]}: {e.read().decode(errors="replace")[:800]}')


def token():
    env = {k: os.environ.get(k) for k in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN')}
    missing = [k for k, v in env.items() if not v]
    if missing:
        sys.exit('Eksik ortam değişkeni: ' + ', '.join(missing))
    data = urllib.parse.urlencode({
        'client_id': env['YT_CLIENT_ID'], 'client_secret': env['YT_CLIENT_SECRET'],
        'refresh_token': env['YT_REFRESH_TOKEN'], 'grant_type': 'refresh_token'}).encode()
    return _req('POST', 'https://oauth2.googleapis.com/token', data,
                {'Content-Type': 'application/x-www-form-urlencoded'})['access_token']


def _auth(tok, extra=None):
    h = {'Authorization': f'Bearer {tok}'}
    h.update(extra or {})
    return h


def get(tok, path, **params):
    return _req('GET', f'{API}/{path}?{urllib.parse.urlencode(params)}', headers=_auth(tok))


def channel(tok):
    items = get(tok, 'channels', part='snippet,statistics', mine='true').get('items', [])
    if not items:
        sys.exit('Bu hesaba bağlı YouTube kanalı bulunamadı.')
    return items[0]


def upload(tok, spec, path, privacy):
    meta = {
        'snippet': {'title': spec['title'][:100], 'description': spec.get('description', ''),
                    'tags': spec.get('tags', []), 'categoryId': str(spec.get('category_id', '24'))},
        'status': {'privacyStatus': privacy, 'selfDeclaredMadeForKids': False},
    }
    size = os.path.getsize(path)
    mime = mimetypes.guess_type(path)[0] or 'video/mp4'
    r, _ = _req('POST', f'{UPLOAD}/videos?uploadType=resumable&part=snippet,status',
                json.dumps(meta).encode(),
                _auth(tok, {'Content-Type': 'application/json; charset=UTF-8',
                            'X-Upload-Content-Length': str(size), 'X-Upload-Content-Type': mime}), raw=True)
    loc = r.headers['Location']
    with open(path, 'rb') as f:
        res = _req('PUT', loc, f.read(), _auth(tok, {'Content-Type': mime, 'Content-Length': str(size)}))
    return res


def thumb(tok, vid, img):
    with open(img, 'rb') as f:
        return _req('POST', f'{UPLOAD}/thumbnails/set?videoId={vid}', f.read(),
                    _auth(tok, {'Content-Type': mimetypes.guess_type(img)[0] or 'image/png'}))


def comments(tok, days):
    ch = channel(tok)['id']
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    out, page = [], None
    while True:
        p = dict(part='snippet', allThreadsRelatedToChannelId=ch, maxResults=100, order='time', textFormat='plainText')
        if page:
            p['pageToken'] = page
        res = get(tok, 'commentThreads', **p)
        for it in res.get('items', []):
            top = it['snippet']['topLevelComment']['snippet']
            when = dt.datetime.fromisoformat(top['publishedAt'].replace('Z', '+00:00'))
            if when < since:
                return out
            out.append({'comment_id': it['snippet']['topLevelComment']['id'], 'video': it['snippet'].get('videoId'),
                        'author': top.get('authorDisplayName'), 'author_channel': top.get('authorChannelId', {}).get('value'),
                        'text': top.get('textDisplay'), 'published_at': top['publishedAt'],
                        'reply_count': it['snippet'].get('totalReplyCount', 0), 'likes': top.get('likeCount', 0),
                        'is_own': top.get('authorChannelId', {}).get('value') == ch})
        page = res.get('nextPageToken')
        if not page:
            return out


def reply(tok, parent, text):
    body = {'snippet': {'parentId': parent, 'textOriginal': text}}
    return _req('POST', f'{API}/comments?part=snippet', json.dumps(body).encode(),
                _auth(tok, {'Content-Type': 'application/json; charset=UTF-8'}))


def stats(tok, days):
    end = dt.date.today(); start = end - dt.timedelta(days=days)
    p = dict(ids='channel==MINE', startDate=start.isoformat(), endDate=end.isoformat(), dimensions='video',
             metrics='views,engagedViews,averageViewPercentage,likes,comments,shares,subscribersGained',
             sort='-views', maxResults=200)
    return _req('GET', f'{ANALYTICS}?{urllib.parse.urlencode(p)}', headers=_auth(tok))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('check')
    u = sub.add_parser('upload'); u.add_argument('spec'); u.add_argument('--file'); u.add_argument('--privacy', default='private', choices=['private', 'unlisted', 'public'])
    t = sub.add_parser('thumb'); t.add_argument('video'); t.add_argument('image')
    c = sub.add_parser('comments'); c.add_argument('--days', type=int, default=3)
    r = sub.add_parser('reply'); r.add_argument('comment_id'); r.add_argument('text')
    s = sub.add_parser('stats'); s.add_argument('--days', type=int, default=28)
    a = ap.parse_args()
    tok = token()
    if a.cmd == 'check':
        ch = channel(tok)
        print(json.dumps({'id': ch['id'], 'title': ch['snippet']['title'], **ch['statistics']}, ensure_ascii=False))
    elif a.cmd == 'upload':
        spec = json.load(open(a.spec))
        path = a.file or os.path.join(HERE, '..', '..', 'media', 'shorts', spec['id'] + '.mp4')
        res = upload(tok, spec, path, a.privacy)
        print(json.dumps({'video_id': res.get('id'), 'privacy': res.get('status', {}).get('privacyStatus'),
                          'locked_private_until_audit': a.privacy != 'private' and res.get('status', {}).get('privacyStatus') == 'private'}))
    elif a.cmd == 'thumb':
        print(json.dumps(thumb(tok, a.video, a.image)))
    elif a.cmd == 'comments':
        for row in comments(tok, a.days):
            print(json.dumps(row, ensure_ascii=False))
    elif a.cmd == 'reply':
        print(json.dumps({'reply_id': reply(tok, a.comment_id, a.text).get('id')}))
    elif a.cmd == 'stats':
        print(json.dumps(stats(tok, a.days), ensure_ascii=False))


if __name__ == '__main__':
    main()
