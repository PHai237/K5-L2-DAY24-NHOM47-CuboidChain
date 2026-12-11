'use strict';
const member = document.querySelector('#member');
const form = document.querySelector('#ticket');
const status = document.querySelector('#status');
const download = document.querySelector('#download');
const key = () => 'NHOM47-Day24-exit-v1-' + member.value;
const answers = () => Object.fromEntries(new FormData(form));
function update(save = false) {
  const values = answers();
  const count = ['q1', 'q2', 'q3'].filter(q => /^[A-D]$/.test(values[q] || '')).length;
  let stored = true;
  if (save && member.value) {
    try { localStorage.setItem(key(), JSON.stringify(values)); } catch { stored = false; }
  }
  download.disabled = !member.value || count !== 3;
  status.textContent = member.value
    ? `${member.value}: đã chọn ${count}/3 câu. ` + (stored ? 'Nháp lưu trên trình duyệt; chưa nộp cho Coach.' : 'Không lưu được nháp; hãy tải phiếu khi điền đủ.')
    : 'Chọn tên của mình trước khi trả lời.';
  for (const input of form.querySelectorAll('input')) input.disabled = !member.value;
}
member.addEventListener('change', () => {
  form.reset();
  try {
    const draft = JSON.parse(localStorage.getItem(key()) || '{}');
    for (const q of ['q1', 'q2', 'q3']) {
      if (/^[A-D]$/.test(draft[q] || '')) form.querySelector(`input[name="${q}"][value="${draft[q]}"]`).checked = true;
    }
  } catch { /* Keep an empty form when storage is unavailable or invalid. */ }
  update();
});
form.addEventListener('change', () => update(true));
download.addEventListener('click', () => {
  if (download.disabled) return;
  const values = answers();
  const text = ['EXIT TICKET DAY 24 - NHOM47', `Nguoi lam: ${member.options[member.selectedIndex].text}`,
    'Nguon: docs/lab-day24.html, muc 12', '', ...['q1', 'q2', 'q3'].map((q, i) => `Cau ${i + 1}: ${values[q]}`),
    '', 'Phieu tra loi ca nhan. Nop cho Coach theo huong dan cua lop.', ''].join('\r\n');
  const url = URL.createObjectURL(new Blob(['\ufeff' + text], {type: 'text/plain;charset=utf-8'}));
  const link = document.createElement('a');
  link.href = url; link.download = `DAY24_NHOM47_exit_${member.value}.txt`; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
document.querySelector('#print').addEventListener('click', () => window.print());
update();
