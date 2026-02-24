// 等待DOM加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 获取所有加减按钮和数量输入框
    // 使用类选择器适配多个商品，避免ID重复问题
    const minusButtons = document.querySelectorAll('.quantity-btn.minus');
    const plusButtons = document.querySelectorAll('.quantity-btn.plus');
    const quantityInputs = document.querySelectorAll('.quantity-input');

    // 为所有减按钮绑定事件
    minusButtons.forEach(button => {
        button.addEventListener('click', function() {
            const input = this.nextElementSibling; // 获取下面相邻的数量输入框
            let value = parseInt(input.value);
            if (value > 1) {
                input.value = value - 1;
                updateCartTotals(input); // 传入输入框元素定位当前商品
            }
        });
    })

    // 为所有加按钮绑定事件
    plusButtons.forEach(button => {
        button.addEventListener('click', function() {
            const input = this.previousElementSibling; // 获取上面相邻的数量输入框
            let value = parseInt(input.value);
            input.value = value + 1;
            updateCartTotals(input); // 传入输入框元素定位当前商品
        });
    });

    // 为所有数量输入框绑定变化事件
    quantityInputs.forEach(input => {
        input.addEventListener('change', function() {
            //值最少为1
            let value = parseInt(this.value) || 1;  //若转换失败，默认为1
            if (value < 1) value = 1;
            this.value = value;
            updateCartTotals(this); // 传入当前输入框元素
        });
    });

    // 更新单个商品总价和购物车总价
function updateCartTotals(quantityInput) {           //quantityInput当前被操作的数量输入框元素
   // 获取当前商品行容器
        const cartItem = quantityInput.closest('.cart-item');

        // 通过容器定位当前商品的相关元素（修复多商品冲突问题）
        const priceElement = cartItem.querySelector('.price');
        const singleTotalElement = cartItem.querySelector('.item-total');
        const cartTotalElement = document.getElementById('cart-total');
        // 从隐藏输入框获取当前商品的购物车ID
        const cartId = cartItem.querySelector('.cart-id').value;

        // 提取单价并转换为数字
        const price = parseFloat(priceElement.textContent.replace('RMB', '').trim());
        // 获取当前数量
        const quantity = parseInt(quantityInput.value);

        // 计算单个商品总价并更新
        const singleTotal = price * quantity;
        singleTotalElement.textContent = singleTotal.toFixed(2) + ' RMB';

        // 计算购物车总价（累加所有商品的总价）
        let cartTotal = 0;
        document.querySelectorAll('.item-total').forEach(element => {
            cartTotal += parseFloat(element.textContent.replace('RMB', '').trim());
        });

        // 更新购物车总价显示
        cartTotalElement.textContent = cartTotal.toFixed(2) + ' RMB';

        // 同步更新数据库（新增：调用接口更新后端数据）
        updateCartInDatabase(cartId, quantity);
    }

    // 同步更新数据库中的购物车数量
    function updateCartInDatabase(cartId, quantity) {
        // 检查是否有全局的sendAjaxPost函数（common.js中定义的）
        if (typeof sendAjaxPost !== 'function') {
            console.error('sendAjaxPost函数未定义，请检查common.js是否正确引入');
            return;
        }

        sendAjaxPost(
            "/vehicle/user/update_cart_quantity/", // 后端接口地址
            {
                cart_id: cartId,  // 购物车ID
                quantity: quantity // 新数量
            },
            function(response) { // 成功回调
                if (!response.success) {
                     alert("设置失败: " + (response.message || '未知错误'));
                }
            },
            function() { // 失败回调
                console.log("网络请求失败，请检查网络连接");
                  alert("请求失败，请重试");
            }
        );
    }

});


// 击时删除购物车
function onclick_deleteCart(cartId){
     if (!confirm('确定删除购物车吗?')) return;

    sendAjaxPost(
        "/vehicle/user/del_my_cart/",
        {cart_id:cartId},
        function(response) {
            if (response.success) {
                location.reload(); // 刷新页面显示新状态
            } else {
                alert("删除购物车失败: " + response.message);
            }
        },
        function() {
            alert("请求失败，请重试");
        }
    )
}

