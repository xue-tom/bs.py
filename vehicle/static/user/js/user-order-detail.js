//订单进行退款
function order_refund(order_id){
    if (!confirm('这个车超级好的，性价比高，确定要退款吗')) return;
    sendAjaxPost(
        "/vehicle/user/to_refund/",
        {order_id: order_id},
        function (response) {
            if (response.success) {
                  alert(response.message);
                  window.location.href = `/vehicle/user/order_detail/?order_id=${order_id}`;
            }else {
                 alert("退款失败: " + response.message)
            }
        },
        function (){
                  alert("请求失败，请重试");
        }
    )
}

//订单取消
function order_cancel(order_id){
    if (!confirm('这个车非常不错，确定要取消吗')) return;
    sendAjaxPost(
        "/vehicle/user/cancel_order/",
        {order_id: order_id},
        function (response) {
            if (response.success) {
                  alert(response.message);
                  window.location.href = `/vehicle/user/order_detail/?order_id=${order_id}`;
            }else {
                 alert("取消失败: " + response.message)
            }
        },
        function (){
                  alert("请求失败，请重试");
        }
    )
}