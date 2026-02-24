// 地址选择功能
document.addEventListener('DOMContentLoaded', function() {
    const addressItems = document.querySelectorAll('.address-item');
    addressItems.forEach(Item => {
        Item.addEventListener('click', function() {
             // 找到当前地址项内的单选框
            const radio = this.querySelector('input[name="address"]');
            if (radio) {
                 // 选中当前单选框
                radio.checked = true;

                 // 更新所有地址项的选中状态样式
                addressItems.forEach(el => el.classList.remove('selected'));  //清除所有选中样式
                this.classList.add('selected');  //添加当前选中样式
            }
        })
    })

});

// 支付按钮点击事件
document.addEventListener('DOMContentLoaded', function () {
    const payBtn = document.querySelector('.pay-btn');
    if (payBtn) {
        payBtn.addEventListener('click', function () {
            if (!confirm('确定付款这个订单吗')) return;
            // 验证是否选择收货地址
            const selectedAddrId = document.querySelector('input[name="address"]:checked').value;
            console.log("选中的地址ID：", selectedAddrId);
            if (!selectedAddrId) {
                alert('请选择收货地址后再支付！');
                return;
            }

            // 获取总价
            const totalSpan = document.querySelector('.summary-total span:last-child'); //选中某个父元素下的最后一个子元素
            const totalPrice = totalSpan.textContent.replace('RMB', '').trim();

             // 从隐藏输入框获取当前商品的购物车ID
            const cart_ids = document.querySelector('.summary-container .cart-id').value;

            // 发送支付请求
            sendAjaxPost(
                "/vehicle/user/to_pay_order/",
                {
                    total_price: totalPrice,
                    address_id: selectedAddrId,
                    cart_ids:cart_ids  //有就是立即购买
                },
                function (response) {
                    if (response.success) {
                        alert(response.message);
                        // 支付成功：跳转到支付结果页（携带订单ID）
                        window.location.href = "/vehicle/user/to_order/?order_id=" + response.order_id;
                    } else {
                        alert(response.message);
                        // 余额不足时，可跳转到充值页面
                        if (response.need_recharge) {
                            if (confirm('您的余额不足，是否前往充值？')) {
                                window.location.href = "/vehicle/user/to_personal/?tab=personal";
                            }
                        }
                    }
                },
                function () {
                    alert('支付请求失败，请重试！');
                });
        });
    }
});

//立即购买返回汽车信息页面,清除单独购物车
function recover_car_info(cart_id){
     window.location.href = `/vehicle/admin/recover_car_info/?order_id=${cart_id}`;
}

// 暂时保存订单功能
function Temporarilysave() {
     // 验证是否选择收货地址
     const selectedAddrId = document.querySelector('input[name="address"]:checked').value;
     if (!selectedAddrId) {
         alert('请选择收货地址后再支付！');
         return;
     }

    // 获取总价
     const totalSpan = document.querySelector('.summary-total span:last-child'); //选中某个父元素下的最后一个子元素
     const totalPrice = totalSpan.textContent.replace('RMB', '').trim();

     // 从隐藏输入框获取当前商品的购物车ID
     const cart_ids = document.querySelector('.summary-container .cart-id').value;

     sendAjaxPost(
                "/vehicle/user/save_order_temporarily/",
                {
                    total_price: totalPrice,
                    address_id: selectedAddrId,
                    cart_ids: cart_ids,
                },
                function (response) {
                    if (response.success) {
                       alert(response.message);
                        // 跳转到我的订单页面
                        window.location.href = "/vehicle/user/to_order/";
                    } else {
                        alert(response.message);
                    }
                },
                function () {
                    alert("请求失败，请稍后再试！");
                }
     );
}
























