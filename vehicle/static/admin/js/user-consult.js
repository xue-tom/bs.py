// 等待DOM加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 咨询状态筛选
    const consultStatus = document.getElementById('consult-status-filter');
    if (consultStatus) {
        consultStatus.addEventListener('change', function (e) {
            const status = e.target.value;
            window.location.href = `/vehicle/admin/index/?status2=${status}&target=user-consultation`;
        });
    }

    // 绑定表单提交事件
    const replyForm = document.getElementById('replyForm');
    if (replyForm) {
        replyForm.addEventListener('submit',replyFormSubmit)
    }
});

//打开模态框，输出默认内容
function openReplyModal(consultId,content) {
    document.getElementById('consultId').value = consultId;
    document.getElementById('consultContent').value = content;
    document.getElementById('replyContent').value = "";

    const modal = new bootstrap.Modal(document.getElementById('ReplyModal'));
    modal.show();
}

// 回复表单提交事件
function replyFormSubmit(e) {
    e.preventDefault();
    const consultId = document.getElementById('consultId').value;
    const replyContent = document.getElementById('replyContent').value.trim();

    if (!replyContent) {
          alert("回复内容不能为空");
           return;
    }

    sendAjaxPost(
        "/vehicle/admin/reply_consult/",
        {
                    consultId: consultId,
                    replyContent: replyContent
        },
        function (response) {
            if (response.success) {
                        const modal = bootstrap.Modal.getInstance(document.getElementById('ReplyModal'));//关闭模态框
                        modal.hide();
                        window.location.href = `/vehicle/admin/index/?target=user-consultation&status=all`;
                    } else {
                        alert("回复失败: " + response.message);
                    }
        },
        function (response) {
            alert("请求失败，请重试");
        }
      );
}

// 删除回复
function deleteConsult(consultId){
            if (!confirm("确定要删除该咨询记录吗？此操作不可恢复！")) return;
        sendAjaxPost(
            "/vehicle/admin/consult_message_delete/",
            {consultId:consultId},
            function (response) {
                if(response.success){
                    window.location.href = `/vehicle/admin/index/?target=user-consultation`;
                }else {
                    alert("删除咨询信息失败: " + response.message)
                }
            },
            function (){
                  alert("请求失败，请重试");
            }
        )
}