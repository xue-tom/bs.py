  let currentUserId = null;

    function loadUsers() {
        fetch("/vehicle/admin/online_consult/users/")
            .then(response => response.json())
            .then(data => {
                if (!data.success) {
                    return;
                }

                const list = document.getElementById("user-list");
                list.innerHTML = "";

                if (data.users.length === 0) {
                    list.innerHTML = "<div class='empty'>暂无在线咨询</div>";
                    return;
                }

                data.users.forEach(user => {
                    const div = document.createElement("div");
                    div.className = "user-item";

                    if (String(user.user_id) === String(currentUserId)) {
                        div.className += " active";
                    }

                    div.innerHTML = `
                        <strong>${user.username}</strong>
                        <br>
                        <small>${user.last_message || ""}</small>
                    `;

                    div.onclick = function () {
                        currentUserId = user.user_id;
                        document.getElementById("chat-title").innerText = "正在与 " + user.username + " 咨询";
                        loadMessages();
                        loadUsers();
                    };

                    list.appendChild(div);
                });
            });
    }

    function loadMessages() {
        if (!currentUserId) {
            return;
        }

        fetch("/vehicle/admin/online_consult/messages/?user_id=" + currentUserId)
            .then(response => response.json())
            .then(data => {
                if (!data.success) {
                    return;
                }

                const box = document.getElementById("chat-box");
                box.innerHTML = "";

                data.messages.forEach(msg => {
                    const div = document.createElement("div");
                    div.className = msg.sender === "admin" ? "msg msg-admin" : "msg msg-user";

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
        if (!currentUserId) {
            alert("请先选择用户");
            return;
        }

        const input = document.getElementById("content");
        const content = input.value.trim();

        if (!content) {
            alert("请输入回复内容");
            return;
        }

        fetch("/vehicle/admin/online_consult/send/", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded"
            },
            body: "user_id=" + encodeURIComponent(currentUserId) + "&content=" + encodeURIComponent(content)
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                input.value = "";
                loadMessages();
                loadUsers();
            } else {
                alert(data.message);
            }
        });
    }

    function clearMessages() {
        if (!currentUserId) {
            alert("请先选择用户");
            return;
        }

        if (!confirm("确定清空该用户的在线咨询记录吗？")) {
            return;
        }

        fetch("/vehicle/admin/online_consult/clear/", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded"
            },
            body: "user_id=" + encodeURIComponent(currentUserId)
        })
        .then(response => response.json())
        .then(data => {
            alert(data.message);

            currentUserId = null;
            document.getElementById("chat-title").innerText = "请选择用户";
            document.getElementById("chat-box").innerHTML = "<div class='empty'>请选择左侧用户查看咨询内容</div>";

            loadUsers();
        });
    }

    document.getElementById("content").addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
            sendMessage();
        }
    });

    // 每3秒刷新用户列表和聊天内容
    setInterval(function () {
        loadUsers();
        loadMessages();
    }, 3000);

    loadUsers();