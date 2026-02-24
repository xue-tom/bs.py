// 等待DOM加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 绑定地址表单提交事件
    const addressForm = document.getElementById('addAddressForm');
    if (addressForm) {
        addressForm.addEventListener('submit', handleAddressFormSubmit);
    }
    // 绑定更改个人信息提交事件
    const personalForm = document.getElementById('personalForm');
    if (personalForm) {
        personalForm.addEventListener('submit', updatepersonalFormSubmit);
    }
    // 绑定编辑地址表单提交事件
    const editAddressForm= document.getElementById('editAddressForm');
    if (editAddressForm) {
        editAddressForm.addEventListener('submit', editAddressFormSubmit);
    }
    //余额充值,绑定模态框中的确认按钮
    const confirmBtn = document.getElementById('confirmRecharge');
    if (confirmBtn) {
        confirmBtn.addEventListener('click',handleRechargeSubmit);
    }
});

// 地址表单提交处理
function handleAddressFormSubmit(e) {            //参数e是事件对象，包含了与表单提交相关的事件信息
    e.preventDefault();// 阻止表单默认提交行为

    // 获取表单输入值
    const sname = document.getElementById('mSname').value.trim();
    const phone = document.getElementById('mPhone').value.trim();
    const address = document.getElementById('mAddress').value.trim();
    const isdefault = document.getElementById('mIsDefault').value;

    // 简单校验必填项
    if (!sname || !phone || !address) {
        alert('请完整填写所有必填项！');
        return;
    }

    // 正则校验手机号（以1开始第二位3-9的11位数字）
    const phoneReg = /^1[3-9]\d{9}$/;
    if (!phoneReg.test(phone)) {
        alert('请输入有效的手机号！');
        return;
    }

    // 打包地址数据
    const address_data = {
        sname: sname,
        phone: phone,
        address: address,
        isdefault: isdefault
    };

    sendAjaxPost(
       "/vehicle/user/add_address/",   // 请求 URL
        address_data,                   // 提交的数据对象
        function(response) {            // 请求成功回调
            if (response.success) {
                alert(response.message);
                location.reload(); // 成功后刷新页面
            } else {
                alert("添加失败: " + response.message);
            }
        },
        function() {                    // 请求失败回调
            alert("请求失败，请重试");
        }
    );

    // 清空表单
    this.reset();

    // 关闭模态框
    const modalEl = document.getElementById('addAddress');
    const modal = bootstrap.Modal.getInstance(modalEl); //Modal.getInstance() 获取当前模态框实例并隐藏
    if (modal) {
        modal.hide();
    }
}

// 设置默认地址
function setDefaultAddress(addressId) {
    if (!confirm('确定要设为默认地址吗?')) return;

    sendAjaxPost(
        "/vehicle/user/set_default_address/",
        { address_id: addressId },
        function(response) {
            if (response.success) {
                alert(response.message);
                location.reload(); // 刷新页面显示新状态
            } else {
                alert("设置失败: " + response.message);
            }
        },
        function() {
            alert("请求失败，请重试");
        }
    );
}

//更改个人信息提交
function updatepersonalFormSubmit(e){
    e.preventDefault(); // 阻止表单默认提交

    // 获取表单值
    const uname = document.getElementById('pname').value.trim();
    const gender = document.getElementById('pgender').value;
    const email = document.getElementById('pemail').value.trim();
    const password = document.getElementById('ppassword').value.trim();

    if (!uname || !email) {
        alert('姓名和邮箱不能为空！');
        return;
    }

    // 邮箱格式校验
    const emailReg = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    if (!emailReg.test(email)) {
        alert('请输入有效的邮箱地址！');
        return;
    }

    if(uname.length<4 || uname.length>9){
        alert('请输入需要4~9位名称！');
        return;
     }

    // 组装数据
    const personal_data = {
        uname: uname,
        gender: gender,
        email: email,
       password: password,
    };

    // 发送 Ajax 请求
    sendAjaxPost(
        "/vehicle/user/update_personal/",
        personal_data,
        function(response) { // 成功回调
            if (response.success) {
                alert(response.message);
                location.reload();
            } else {
                alert("更新失败：" + response.message);
            }
        },
        function() { // 失败回调
            alert("请求失败，请稍后重试");
        }
    );
}

//个人信息，余额充值
// 绑定确认充值按钮点击事件
function handleRechargeSubmit(e){
    e.preventDefault();
    const amount = document.getElementById('rechargeAmount').value.trim();
    const paymentMethod = document.querySelector('input[name="paymentMethod"]:checked').value;  //:checked 伪类选择器用于筛选出被选中的单选按钮

        // 验证金额
    if (!amount || isNaN(amount) || parseFloat(amount) <= 0) {
        alert('请输入有效的充值金额');
        return;
    }

        // 确认充值
    if (!confirm(`确认充值 ${amount} 元吗？`)) {
        return;
    }

    sendAjaxPost(
        "/vehicle/user/recharge/",
        {
            amount: amount,
            payment_method: paymentMethod,
        },
        function(response) {
            if (response.success) {
                alert(response.message);
                // 关闭模态框
                const modalEl = document.getElementById('rechargeModal');
                const modal = bootstrap.Modal.getInstance(modalEl);
                if (modal) {
                    modal.hide();
                }
                // 刷新页面显示新余额
                location.reload();
            }else {
                alert("充值失败："+ response.message);
            }
        },
        function() {
            alert("请求失败，请重试");
        }
    );
}


// 删除地址
function deleteAddress(addressId) {
    if (!confirm('确定要删除这个地址吗?')) return;
    sendAjaxPost(
        "/vehicle/user/delete_address/",
        { address_id: addressId },
        function(response) {
            if (response.success) {
                alert(response.message);
                location.reload();// 刷新页面显示新状态
            }else {
                alert("删除失败: " + response.message);
            }
        },
        function() {
        alert("请求失败，请重试");
        }
        )
}

// 编辑地址
// 地址按钮点击事件
function editAddress(addressId) {
    sendAjaxPost(
        "/vehicle/user/get_address/",
        { address_id: addressId },
        function(response) {
            if (response.success) {
                const address = response.address;
                // 填充表单数据
                $('#editAddressId').val(address.id);
                $('#editSname').val(address.name);
                $('#editPhone').val(address.phone);
                $('#editAddress').val(address.address);
                $('#editIsDefault').val(address.isdefault);

                 // 显示模态框
                const editModal = new bootstrap.Modal(document.getElementById('editAddressModal'));
                editModal.show();
            }else {
                 alert('获取地址信息失败: ' + response.message);
            }
        },
        function() {
            alert('服务器错误，请稍后再试');
        }
    )
}

// 编辑地址表单提交
function editAddressFormSubmit(e){
    e.preventDefault();// 阻止表单默认提交行为

    const addressId = $('#editAddressId').val();
    const sname = $('#editSname').val().trim();
    const phone = $('#editPhone').val().trim();
    const address = $('#editAddress').val().trim();
    const isdefault = $('#editIsDefault').val();

    if (!sname || !phone || !address) {
        alert('请填写完整的地址信息');
        return;
    }

    // 正则校验手机号（以1开始第二位3-9的11位数字）
    const phoneReg = /^1[3-9]\d{9}$/;
    if (!phoneReg.test(phone)) {
        alert('请输入有效的手机号！');
        return;
    }

     // 发送编辑请求
    sendAjaxPost(
        "/vehicle/user/edit_address/",
        {
            'address_id': addressId,
            'sname': sname,
            'phone': phone,
            'address': address,
            'isdefault': isdefault,
            },
        function(response) {
            if (response.success) {
                // 关闭模态框并刷新页面, getInstance() 获取已经创建的模态框
                const editModal = bootstrap.Modal.getInstance(document.getElementById('editAddressModal'));
                editModal.hide();
                location.reload();
            } else {
                alert(response.message);
            }
        },
         function() {
            alert('更新地址失败');
        }
    )
}


