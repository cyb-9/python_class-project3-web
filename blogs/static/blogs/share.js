const shareField = document.getElementById('share-url');
const copyButton = document.getElementById('copy-link');
const shareButton = document.getElementById('native-share');
const shareStatus = document.getElementById('share-status');
const textField = document.getElementById('share-text');
const copyTextButton = document.getElementById('copy-text');
const cardButton = document.getElementById('save-card');

async function copyField(field, message) {
  try {
    await navigator.clipboard.writeText(field.value);
    shareStatus.textContent = message;
  } catch {
    field.focus();
    field.select();
    shareStatus.textContent = '内容已选中，可以手动复制。';
  }
}

copyButton.hidden = false;
copyButton.addEventListener('click', () => copyField(shareField, '链接已复制。'));
copyTextButton.hidden = false;
copyTextButton.addEventListener('click', () => copyField(textField, '文字摘要已复制。'));

if (typeof navigator.share === 'function') {
  shareButton.hidden = false;
  shareButton.addEventListener('click', async () => {
    try {
      await navigator.share({ title: document.title, text: textField.value });
    } catch (error) {
      if (error.name !== 'AbortError') {
        shareStatus.textContent = '无法打开分享菜单，可以复制文字摘要。';
      }
    }
  });
}

function drawLines(ctx, text, x, y, width, lineHeight, limit) {
  const lines = [];
  let line = '';
  for (const character of text.replace(/\s+/gu, ' ').trim()) {
    if (line && ctx.measureText(line + character).width > width) {
      lines.push(line);
      line = '';
    }
    line += character;
  }
  if (line) lines.push(line);
  lines.slice(0, limit).forEach((value, index) => {
    if (index === limit - 1 && lines.length > limit) {
      const characters = Array.from(value);
      while (characters.length && ctx.measureText(characters.join('') + '…').width > width) {
        characters.pop();
      }
      value = characters.join('') + '…';
    }
    ctx.fillText(value, x, y + index * lineHeight);
  });
}

const canvas = document.createElement('canvas');
const ctx = canvas.getContext('2d');
if (ctx && canvas.toBlob) {
  cardButton.hidden = false;
  cardButton.addEventListener('click', () => {
    canvas.width = 900;
    canvas.height = 660;
    ctx.fillStyle = '#e7f1ea';
    ctx.fillRect(0, 0, 900, 660);
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(42, 42, 816, 576);
    ctx.fillStyle = '#f4d57b';
    ctx.fillRect(42, 42, 816, 9);
    ctx.fillStyle = '#175543';
    ctx.font = 'bold 28px "Microsoft YaHei", "PingFang SC", sans-serif';
    ctx.fillText('校园手记', 85, 112);
    ctx.fillStyle = '#19332d';
    ctx.font = 'bold 46px "SimSun", "Songti SC", serif';
    drawLines(ctx, cardButton.dataset.title, 85, 190, 730, 57, 3);
    ctx.fillStyle = '#52645d';
    ctx.font = '25px "Microsoft YaHei", "PingFang SC", sans-serif';
    drawLines(ctx, cardButton.dataset.excerpt, 85, 372, 730, 37, 5);
    ctx.fillStyle = '#175543';
    drawLines(ctx, '作者：' + cardButton.dataset.author, 85, 580, 730, 34, 1);
    canvas.toBlob((blob) => {
      if (!blob) {
        shareStatus.textContent = '无法生成图片，可以复制文字摘要。';
        return;
      }
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = '校园手记-分享卡片.png';
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 30_000);
      shareStatus.textContent = '已生成分享卡片。';
    }, 'image/png');
  });
}
