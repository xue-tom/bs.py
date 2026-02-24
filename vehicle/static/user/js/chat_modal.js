// 等待DOM加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 当模态框显示时加载历史消息
    $('#chatModal').on('shown.bs.modal', function () {
        loadChatHistory();
    });

    // 点击发送按钮
    document.getElementById('sendBtn').addEventListener('click', sendChatMessage);

    // 回车键发送
    document.getElementById('chatInput').addEventListener('keypress', function (e) {
        if (e.key === 'Enter') {
            sendChatMessage();
        }
    });
});

// 加载历史消息
function loadChatHistory() {
    sendAjaxPost(
        "/vehicle/user/consult_message/",
        {}, // 空数据对象，因为 GET 请求通常不带数据
        function(response) {
            const historyContainer = document.getElementById('historyMessages');
            historyContainer.innerHTML = ''; // 清空容器

            if (response.success && response.consult_messages && response.consult_messages.length > 0) {
                response.consult_messages.forEach(msg => {
                    // 添加用户消息
                    const userMessage = `
                        <div class="message-item user-message">
                            <div class="message-sender">我</div>
                            <div class="message-content">${msg.ask}</div>
                        </div>
                    `;
                    historyContainer.innerHTML += userMessage; //将用户消息追加到 DOM 容器中

                    // 如果有回复，添加客服回复
                    if (msg.isreply && msg.reply) {
                        const supportMessage = `
                            <div class="message-item support-message">
                                <div class="message-sender">客服</div>
                                <div class="message-content">${msg.reply}</div>
                            </div>
                        `;
                        historyContainer.innerHTML += supportMessage;
                    }
                });
            } else {
                historyContainer.innerHTML = '<div style="color:#999; font-size:14px;">暂无历史消息</div>';
            }
            scrollChatToBottom();
        },
        function() {
            alert("加载历史消息失败，请重试");
        }
    );
}

// 发送消息函数
function sendChatMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    if (!message) return;

    // 使用 sendAjaxPost 替代直接的 $.ajax
    sendAjaxPost(
        "/vehicle/user/send_consult_message/",
        { message: message },
        function(response) {
            if (response.success) {
                // 重新加载所有消息（包括刚发送的）
                loadChatHistory();
                input.value = ''; // 清空输入框
            } else {
                alert(response.message);
            }
        },
        function() {
            alert("消息发送失败，请重试");
        }
    );
}

// 滚动到底部
function scrollChatToBottom() {
    const msgContainer = document.getElementById('chatMessages'); //获取消息容器
    //scrollTop：表示滚动条距离顶部的距离
    msgContainer.scrollTop = msgContainer.scrollHeight;  //scrollHeight：表示元素内容的总高度
}