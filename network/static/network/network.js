function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(";").shift();
  return null;
}

document.addEventListener("click", event => {
    const btn = event.target.closest(".edit-post-btn");
    if (!btn) return;

    const card = btn.closest("[data-post-id]");
    if (card.querySelector("textarea"))
        return;
    const postId = card.dataset.postId;
    const contentEl = card.querySelector(".post-content");
    const originalText = contentEl.textContent;

    contentEl.hidden = true;
    btn.hidden = true;

    const editor = document.createElement("div");
    const textarea = document.createElement("textarea");
    textarea.value = originalText;

    const saveBtn = document.createElement("button");
    saveBtn.type = "button";
    saveBtn.textContent = "Save";

    const cancelBtn = document.createElement("button");
    cancelBtn.type = "button";
    cancelBtn.textContent = "Cancel";

    editor.append(textarea, saveBtn, cancelBtn);
    contentEl.after(editor);

    cancelBtn.addEventListener("click", () => {
    editor.remove();
    contentEl.hidden = false;
    btn.hidden = false;
    });

    saveBtn.addEventListener("click", async () => {
    saveBtn.disabled = true;
    const res = await fetch(`/posts/${postId}/edit`, {
        method: "PUT",
        headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
        },
        body: JSON.stringify({ content: textarea.value }),
    });

    const data = await res.json();
    if (!res.ok) {
        saveBtn.disabled = false;
        return;
    }

    contentEl.textContent = data.content;
    editor.remove();
    contentEl.hidden = false;
    btn.hidden = false;
    });
})
document.addEventListener("click", async event => {
    
    const likeBtn = event.target.closest(".like-btn");
    if (!likeBtn) return;
    

    const card = likeBtn.closest("[data-post-id]");
    const postId = card.dataset.postId;
    const countEl = card.querySelector(".like-count");
    const res = await fetch(`/posts/${postId}/like`, {
        method: "POST",
        headers: {
            "X-CSRFToken": getCookie("csrftoken"),
        },
    });

    if (!res.ok) return;

    const data = await res.json();
    countEl.textContent = data.likes_count;
    likeBtn.setAttribute("aria-pressed", data.liked);
    likeBtn.innerHTML = data.liked ? "&#128078;" : "&#128077;";
})