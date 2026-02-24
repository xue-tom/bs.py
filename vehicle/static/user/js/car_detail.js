// 点击时加入购物车功能
function onclick_addToCart(carId){
    sendAjaxPost(
        "/vehicle/user/to_add_my_cart/",
        {car_id:carId},
        function(response) {
            if (response.success) {
                alert(response.message);
                if (confirm('是否前往购物车？')) {
                        window.location.href = "/vehicle/user/to_my_cart/";
                    }else {
                      location.reload(); // 刷新页面显示新状态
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

// 点击立即购买
function onclick_buyNow(carId){
       if (!confirm('确认立即购买？')) return;

    sendAjaxPost(
        "/vehicle/user/detail_pay/",
        {car_id:carId,is_direct_buy: true},
        function(response) {
            if (response.success) {
                alert(response.message);
                window.location.href = "/vehicle/user/detail_confirm_order/?cart_id=" + response.cart_id + "&is_direct_buy=true";
            } else {
                alert("立即购买失败: " + response.message);
            }
        },
        function() {
            alert("请求失败，请重试");
        }
    )
}

//汽车收藏
function toggleFavorite(car_id){
    sendAjaxPost(
        "/vehicle/user/toggle_favorite/",
        {car_id:car_id},
        function(response) {
            if (response.success) {
                location.href = `/vehicle/user/to_detail/${car_id}`;
            }else {
                 alert("收藏失败: " + response.message);
            }
        },
         function() {
            alert('请求失败，请重试');
        }
    )
}