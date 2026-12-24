// Progressive enhancement: the form works without JavaScript.
const titleField = document.getElementById('id_title');
const bodyField = document.getElementById('id_text');
const titleCount = document.getElementById('title-count');
const bodyCount = document.getElementById('body-count');
if (titleField && bodyField && titleCount && bodyCount) {
  const updateCounts = () => {
    titleCount.textContent = `${Array.from(titleField.value).length} / 200 字`;
    const count = Array.from(bodyField.value.replace(/\s/gu, '')).length;
    bodyCount.textContent = count ? `正文 ${count} 字` : '写下你的第一句话吧';
  };
  titleField.addEventListener('input', updateCounts);
  bodyField.addEventListener('input', updateCounts);
  updateCounts();
}
