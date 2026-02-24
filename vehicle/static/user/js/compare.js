 // 移除对比车辆
function removeFromCompare(car_id) {
            if (confirm('确定要从对比列表中移除这辆车吗？')) {
            sendAjaxPost(
                "/vehicle/user/delete_from_compare/",
                {car_id:car_id},
                function(response) {
                    if (response.success) {
                         window.location.href = '/vehicle/user/car_info_compare/';
                    }else {
                         alert("删除失败: " + response.message);
                    }
                },
                 function() {
                    alert('请求失败，请重试');
                }
            )
        }
}

  // 清空对比列表
function clearCompareList() {
            if (confirm('确定要清空所有对比车辆吗？')) {
                sendAjaxPost(
                "/vehicle/user/delete_from_compare/",
                {clear_all: '1' },
                function(response) {
                    if (response.success) {
                         window.location.href = '/vehicle/user/car_info_compare/';
                    }else {
                         alert("删除失败: " + response.message);
                    }
                },
                 function() {
                    alert('请求失败，请重试');
                }
            )
        }
 }

// 点击时加入购物车功能
function addToCart(carId){
    sendAjaxPost(
        "/vehicle/user/to_add_my_cart/",
        {car_id:carId},
        function(response) {
            if (response.success) {
                alert(response.message);
                if (confirm('是否前往购物车？')) {
                        window.location.href = "/vehicle/user/to_my_cart/";
                    }else {
                      window.location.reload(); // 刷新页面显示新状态
                }
            } else {
                alert("加入购物车失败: " + response.message);
            }
        },
        function() {
            alert("请求失败，请重试");
        }
    )
}