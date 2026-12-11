"""Build a private, offline queue of machine flags for human verification."""
import argparse
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit
import secrets

ROOT = Path(__file__).resolve().parents[1]


def build(report):
    cards = []
    for frame, item in report['frames'].items():
        for box in item['versions']['current']:
            for flag in box['flags']:
                if flag['rule'] == 'R_DAY':
                    delta = box['bottom'] - box['ground']
                    reason = (f"Đáy hộp {box['bottom']:.3f} m; mặt đất ước lượng {box['ground']:.3f} m. "
                              f"Đáy {'cao' if delta > 0 else 'thấp'} hơn ước lượng {abs(delta):.3f} m, vượt 0,30 m. "
                              'Ước lượng mặt đất có thể sai; cần xem Side/Front và camera.')
                    title = 'Đáy hộp có thể nổi hoặc chìm'
                elif flag['rule'] == 'R_SIZE':
                    reason = 'Kích thước ngoài khoảng tham chiếu của checker: ' + flag['detail'] + '. Đối chiếu vật thật và guideline; không sửa chỉ để hết cờ.'
                    title = 'Kích thước hộp cần xem lại'
                else:
                    title, reason = 'Cần xem lại', flag['detail']
                cards.append(dict(number=len(cards)+1, part='L1', round=1, turn=2,
                    snapshot_sha256=report['current']['sha256'], frame=frame,
                    frame_index=item['index'], box_id=box['id'], cls=box['cls'],
                    code=flag['code'], title=title, reason=reason,
                    point_count=box['point_count'], source='checks_starter.py',
                    object_url=f"http://localhost:8080/tasks/{report['metadata']['task']}/jobs/{report['metadata']['job']}?frame={item['index']}&type=shape&serverID={box['id']}"))
    return cards


def render(cards, sha):
    # Local file only; JSON escaping prevents annotation text closing the script.
    payload = json.dumps(cards, ensure_ascii=False).replace('<', '\\u003c')
    return '''<!doctype html><html lang="vi"><meta charset="utf-8"><title>Gợi ý kiểm L1 — Dương K1</title>
<style>body{font:17px system-ui;background:#f1f5f8;color:#173044;max-width:1000px;margin:auto;padding:20px}article{background:white;border:1px solid #b9cbd6;border-radius:10px;padding:18px;margin:18px 0}h2{margin-top:0}a,button{display:inline-block;padding:10px;margin:5px;border:1px solid #648397;border-radius:5px;background:white;color:#145673;font:inherit;cursor:pointer}p{line-height:1.6}.notice{padding:15px;background:#fff2d5}.state{font-weight:bold}textarea{display:block;width:95%;font:inherit;padding:8px}</style>
<h1>L1 — bài của Hải · Dương kiểm K1</h1>
<p class="notice">Danh sách này là gợi ý của script, chưa phải lỗi đã xác nhận. Lượt kiểm này có tham khảo cờ script. Dương mở từng hộp, xem các view và camera, rồi quyết định. Vẫn phải kiểm các hộp khác và rà vật thiếu E5.</p>
<p>1. Bấm <b>Xem hộp trong CVAT</b>. 2. Đọc số nhỏ trong Objects. 3. Nếu có lỗi, mở phiếu và ghi điều trực tiếp quan sát; nếu cờ không đúng, đánh dấu bỏ qua tại đây.</p>
<p id="summary"></p><div id="cards"></div>
<script>
const cards=PAYLOAD, sha=SHA, root=document.getElementById('cards');
let saved={};try{saved=JSON.parse(localStorage.getItem('day24-review-queue/'+sha)||'{}');}catch{}
function persist(){localStorage.setItem('day24-review-queue/'+sha,JSON.stringify(saved));}
function el(tag,text){const e=document.createElement(tag);e.textContent=text;return e;}
document.getElementById('summary').textContent=cards.length+' gợi ý · '+new Set(cards.map(c=>c.frame+'/'+c.box_id)).size+' hộp. Ký hiệu gợi ý không phải số Objects CVAT.';
for(const c of cards){const key=c.frame+'/'+c.box_id+'/'+c.code, card=document.createElement('article');
card.append(el('h2','Gợi ý '+c.number+' · CVAT frame '+c.frame_index+' ('+c.frame+') · '+c.cls+' · '+c.code));
card.append(el('p',c.title+': '+c.reason));card.append(el('p',c.point_count+' điểm nằm trong hộp. Số điểm không tự xác nhận vật thật hay hộp ma.'));
const open=el('a','Xem hộp trong CVAT');open.href=c.object_url;open.target='_blank';open.rel='noreferrer';card.append(open);
const audit=el('a','Có lỗi — mở phiếu ghi bằng chứng');audit.href='http://127.0.0.1:8764/#candidate='+encodeURIComponent(JSON.stringify(c));audit.target='day24-audit';card.append(audit);
const no=el('button','Không phải lỗi'),pending=el('button','Để xem lại');card.append(no,pending);
const note=document.createElement('textarea');note.placeholder='Lý do bỏ qua / điều cần xem lại (ghi chú riêng, không phải audit)';note.value=saved[key]?.note||'';card.append(note);
const state=el('p','');state.className='state';card.append(state);
function refresh(){state.textContent=({rejected:'Dương đánh dấu cờ không đúng',opened:'Đã mở phiếu; chưa có xác nhận audit tại trang này',pending:'Chưa kết luận'})[saved[key]?.status||'pending'];}
function save(status){saved[key]={status,note:note.value};persist();refresh();}
no.onclick=()=>save('rejected');pending.onclick=()=>save('pending');audit.onclick=()=>save('opened');note.oninput=()=>save(saved[key]?.status||'pending');refresh();root.append(card);}
</script></html>'''.replace('PAYLOAD', payload).replace('SHA', json.dumps(sha))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--serve', action='store_true')
    parser.add_argument('--port', type=int, default=8768)
    args = parser.parse_args()
    if not args.out.resolve().is_relative_to((ROOT/'local').resolve()):
        parser.error('Review data must stay local/')
    report = json.loads(args.report.read_text(encoding='utf-8'))
    cards = build(report)
    with args.out.open('x', encoding='utf-8') as stream:
        stream.write(render(cards, report['current']['sha256']))
    print(f'{len(cards)} machine suggestions; no audit created: {args.out}')
    if args.serve:
        token = secrets.token_urlsafe(32)
        page = args.out.read_bytes()
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_GET(self):
                route = urlsplit(self.path)
                allowed = (self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'
                           and route.path == '/' and secrets.compare_digest(parse_qs(route.query).get('token', [''])[0], token))
                data = page if allowed else b'Private review queue; open its complete local URL.'
                self.send_response(200 if allowed else 403)
                self.send_header('Content-Type', 'text/html; charset=utf-8' if allowed else 'text/plain')
                self.send_header('Cache-Control', 'no-store')
                self.send_header('X-Content-Type-Options', 'nosniff')
                self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
                self.end_headers()
                self.wfile.write(data)
        with HTTPServer(('127.0.0.1', args.port), Handler) as server:
            print(f'http://127.0.0.1:{server.server_port}/?token={token}', flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == '__main__':
    main()
