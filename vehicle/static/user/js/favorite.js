//取消收藏
function cancelFavorite(car_id){
    if (!confirm("确定要取消收藏这款车辆吗？")) {
        return;
    }

    sendAjaxPost(
        "/vehicle/user/cancel_favorite/",
        {car_id:car_id},
        function(response) {
            if (response.success) {
                 window.location.reload();
            }else {
                 alert("取消收藏失败: " + response.message);
            }
        },
         function() {
            alert('请求失败，请重试');
        }
    )
}