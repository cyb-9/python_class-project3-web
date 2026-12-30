const shareField = document.getElementById('share-url');
const copyButton = document.getElementById('copy-link');
const shareButton = document.getElementById('native-share');
const shareStatus = document.getElementById('share-status');

copyButton.hidden = false;
copyButton.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(shareField.value);
    shareStatus.textContent = '链接已复制。';
  } catch {
    shareField.focus();
    shareField.select();
    shareStatus.textContent = '链接已选中，可以手动复制。';
  }
});

if (typeof navigator.share === 'function') {
  shareButton.hidden = false;
  shareButton.addEventListener('click', async () => {
    try {
      await navigator.share({ title: document.title, url: shareField.value });
    } catch (error) {
      if (error.name !== 'AbortError') {
        shareStatus.textContent = '无法打开分享菜单，可以复制文章链接。';
      }
    }
  });
}
