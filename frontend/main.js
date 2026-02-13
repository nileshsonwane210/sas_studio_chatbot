async function ask() {
    let q = document.getElementById("query").value;
    if (!q) return;

    append(q, "user");
    document.getElementById("query").value = "";

    append("Thinking...", "bot");

    let res = await fetch("http://localhost:8000/query", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ query: q, k: 4 })
    });

    let data = await res.json();

    removeThinking();
    append(data.answer, "bot", JSON.stringify(data.sources));
}

function append(text, cls, meta="") {
    let div = document.createElement("div");
    div.className = "msg " + cls;
    div.innerHTML = `<div>${text}</div>` + (meta ? `<div class='meta'>${meta}</div>` : "");
    document.getElementById("chat").appendChild(div);
}

function removeThinking() {
    let chat = document.getElementById("chat");
    let msgs = chat.getElementsByClassName("bot");
    if (msgs.length && msgs[msgs.length - 1].innerText.includes("Thinking")) {
        chat.removeChild(msgs[msgs.length - 1]);
    }
}
