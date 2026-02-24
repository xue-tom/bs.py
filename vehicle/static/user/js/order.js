// 订单状态切换
document.querySelectorAll('.order-tab').forEach(tab => {
    tab.addEventListener('click', function() {
        const status = this.getAttribute('data-status');
        // 跳转到对应状态的订单页面（通过URL参数传递状态）
        window.location.href = `/vehicle/user/to_order/?status=${status}`;
    });
});

// 为所有查看详情按钮绑定点击事件
function check_order_detail(order_id){
    window.location.href = `/vehicle/user/order_detail/?order_id=${order_id}`;
}

// 为所有退款按钮绑定点击事件
document.querySelectorAll('.view-refund').forEach(button => {
    button.addEventListener('click', function() {
         if (!confirm('这辆车性价比很高的，确定要退款吗?')) return;
        // 获取订单ID
        const orderId = this.getAttribute('data-order-id');

        // 验证ID存在性
        if (!orderId) {
            alert('无法获取商品信息，请稍后重试');
        }

     sendAjaxPost(
        "/vehicle/user/to_refund/",
        { order_id:orderId },
        function(response) {
            if (response.success) {
                alert(response.message);
                location.reload();// 刷新页面显示新状态
            }else {
                alert("退款失败: " + response.message);
            }
        },
        function() {
        alert("请求失败，请重试");
        }
        )
    });
});

//立即支付点击事件
function PayNow(order_id){
    if (!confirm('确定付款这个订单吗')) return;
    sendAjaxPost(
        "/vehicle/user/new_pay_order/",
        { order_id:order_id},
        function(response) {
            if (response.success) {
                alert(response.message);
                location.reload();// 刷新页面显示新状态
            }else {
                 alert("支付失败: " + response.message);
                 if (response.need_recharge){
                     if (confirm('您的余额不足，是否前往充值？')) {
                         window.location.href = "/vehicle/user/to_personal/?tab=personal";
                    }
                }
            }
        },
        function() {
        alert("请求失败，请重试");
        }
    )
}


