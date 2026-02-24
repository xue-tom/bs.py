function loadMessages() {
        fetch("/vehicle/user/online_consult/messages/")
            .then(response => response.json())
            .then(data => {
                if (!data.success) {
                    return;
                }

                const box = document.getElementById("chat-box");
                box.innerHTML = "";

                data.messages.forEach(msg => {
                    const div = document.createElement("div");
                    div.className = msg.sender === "user" ? "msg msg-user" : "msg msg-admin";

                    div.innerHTML = `
                        <div class="msg-content">
                            <strong>${msg.sender_name}</strong>：${msg.content}
                            <span class="msg-time">${msg.time}</span>
                        </div>
                    `;

                    box.appendChild(div);
                });

                box.scrollTop = box.scrollHeight;
            });
    }

    function sendMessage() {
        const input = document.getElementById("content");
        const content = input.value.trim();

        if (!content) {
            alert("请输入内容");
            return;
        }

        fetch("/vehicle/user/online_consult/send/", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded"
            },
            body: "content=" + encodeURIComponent(content)
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                input.value = "";
                loadMessages();
            } else {
                alert(data.message);
            }
        });
    }

    document.getElementById("content").addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
            sendMessage();
        }
    });

    // 每3秒刷新一次，模拟简单实时聊天
    setInterval(loadMessages, 3000);

    loadMessages();