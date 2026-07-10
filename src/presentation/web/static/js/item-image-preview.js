(function () {
  const input = document.getElementById("item-image-input");
  if (!input) {
    return;
  }

  const previewTargetId = input.dataset.previewTarget;
  if (!previewTargetId) {
    return;
  }

  const previewWrap = document.getElementById(previewTargetId);
  if (!previewWrap) {
    return;
  }

  const previewImg = previewWrap.querySelector("img");
  if (!previewImg) {
    return;
  }

  let previousObjectUrl = null;

  function clearPreview() {
    if (previousObjectUrl) {
      URL.revokeObjectURL(previousObjectUrl);
      previousObjectUrl = null;
    }
    previewImg.src = "";
    previewWrap.hidden = true;
  }

  input.addEventListener("change", function () {
    const file = input.files && input.files[0] ? input.files[0] : null;
    if (!file) {
      clearPreview();
      return;
    }

    if (previousObjectUrl) {
      URL.revokeObjectURL(previousObjectUrl);
      previousObjectUrl = null;
    }

    previousObjectUrl = URL.createObjectURL(file);
    previewImg.src = previousObjectUrl;
    previewWrap.hidden = false;
  });
})();
