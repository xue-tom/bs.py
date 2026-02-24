// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function () {
    //通过url进行判断,使其他页面能够跳转到对应位置
    // 获取URL中的target参数
    const urlParams = new URLSearchParams(window.location.search); //创建一个用于解析和操作查询参数的对象
    const target = urlParams.get('target');  //从解析后的参数中获取键为target的值

if (target) {
        // 优先查找子菜单项（.submenu-item）
        let targetItem = document.querySelector(`.submenu-item[data-target="${target}"]`);
        // 如果子菜单项不存在，查找主菜单项（.menu-item）
        if (!targetItem) {
            targetItem = document.querySelector(`.menu-item[data-target="${target}"]`);
        }
        // 如果找到目标元素，直接调用切换函数
        if (targetItem) {
            switchToModule(targetItem); // 直接调用核心切换函数
        }
    }else {
     // 没有 target 时，默认选中首页管理第一个子菜单
        const defaultSubmenuItem = document.querySelector('.menu-item[data-target="home-dashboard"]');
        if (defaultSubmenuItem) {
            switchToModule(defaultSubmenuItem);
        }
    }

    // 处理无下级菜单的主菜单点击（首页）
    const mainMenuItems = document.querySelectorAll('.menu-item:not(.has-submenu)');  //排除带有has-submenu类的元素
    mainMenuItems.forEach(item => {
        item.addEventListener('click', function (e) {
            e.preventDefault();
         // 切换到当前主菜单对应的模块
            switchToModule(this);
        });
    });

    // 处理有下级菜单的主菜单（折叠/展开功能）
    const submenuToggles = document.querySelectorAll('.submenu-toggle');
    submenuToggles.forEach(toggle => {     //除首页的主菜单循序
        toggle.addEventListener('click', function (e) {
               //查找当前元素所在的最近的主菜单容器《li》
            const menuItem = this.closest('.menu-item.has-submenu');
              // 切换子菜单折叠状态
            const submenu = menuItem.querySelector('.submenu'); //对应的全部子菜单
            submenu.classList.toggle('collapsed');  // 切换子菜单折叠状态

            // 如果点击的是未激活的主菜单，先激活它
            if (!menuItem.classList.contains('active')) {  //是否包含active类
                // 移除所有主菜单活跃状态
                document.querySelectorAll('.menu-item').forEach(item => {
                    item.classList.remove('active');
                });
                menuItem.classList.add('active');

                // 显示第一个子菜单内容
                const firstSubmenuItem = menuItem.querySelector('.submenu-item');
                if (firstSubmenuItem) {
                    switchToModule(firstSubmenuItem);  //切换模块的函数，传入找到的第一个子菜单项,自动显示第一个子菜单
                }
            }
        });
    });

    // 子菜单项点击事件
    const submenuItems = document.querySelectorAll('.submenu-item');
    submenuItems.forEach(item => {
        item.addEventListener('click', function (e) {
            e.preventDefault();
            switchToModule(this); // 切换到当前子菜单对应的模块
        });
    });

    // 切换到指定模块的函数
        function switchToModule(item) {
            // 移除所有菜单的活跃状态
            document.querySelectorAll('.menu-item, .submenu-item').forEach(el => {
                el.classList.remove('active');
            });
            // 为当前元素添加活跃状态
            item.classList.add('active');

            // 展开父菜单（如果是子菜单项）
            const parentMenu = item.closest('.menu-item.has-submenu');
            if (parentMenu) {
                parentMenu.classList.add('active');
                parentMenu.querySelector('.submenu').classList.remove('collapsed'); // 展开子菜单
            }

            // 显示对应的模块内容
            const targetId = item.getAttribute('data-target');
            if (targetId) {
                document.querySelectorAll('.management-module').forEach(module => {
                    module.classList.remove('active');
                });
                const targetModule = document.getElementById(targetId);
                if (targetModule) {
                    targetModule.classList.add('active');
                }
            }
        }

    // 隐藏所有模块
    function hideAllModules() {
        document.querySelectorAll('.management-module').forEach(module => {
            module.classList.remove('active');  //隐藏内容区
        });
    }

    // 绑定用户信息提交事件
    const addUserForm = document.getElementById('addUserForm');
    if (addUserForm) {
        addUserForm.addEventListener('submit', handleAddUserFormSubmit);
    }

    // 绑定颜色信息提交事件
    const addColorForm = document.getElementById('addColorForm');
    if (addColorForm) {
        addColorForm.addEventListener('submit',handleColorFormSubmit)
    }

    // 绑定汽车类型信息提交事件
    const categoryForm = document.getElementById('categoryForm');
    if (categoryForm) {
        categoryForm.addEventListener('submit',handlecategoryFormSubmit)
    }

    // 绑定汽车品牌信息提交事件
    const brandForm = document.getElementById('brandForm');
    if (brandForm) {
        brandForm.addEventListener('submit',handlebrandFormSubmit)
    }

    // 绑定订单状态筛选
    const status = document.getElementById('order-status-filter');
    if (status) {
        status.addEventListener('change',function (event) {
            event.preventDefault();
            const status = event.target.value;  //e.target 触发事件的元素
            window.location.href = `/vehicle/admin/index/?status=${status}&target=order-management`;
        })
    }

    // 添加用户按钮点击事件
    document.getElementById('add-user-btn').addEventListener('click', function () {
       // 重置表单
        document.getElementById('addUserForm').reset();
        // 设置隐藏字段为空（表示添加操作）
        document.getElementById('userId').value = '';
        // 更改模态框标题
        document.getElementById('UserModalTitle').textContent = '添加新用户';

        const userModal = new bootstrap.Modal(document.getElementById('UserModal'));
        userModal.show();
    });

    // 添加颜色按钮点击事件
    document.getElementById('add-color-btn').addEventListener('click', function () {
        // 重置表单（清空输入框和隐藏字段）
        document.getElementById('addColorForm').reset();
        // 设置隐藏字段为空（标识为添加操作）
        document.getElementById('colorId').value = '';
        // 更改模态框标题
        document.getElementById('ColorModalTitle').textContent = '添加新颜色';
    });

   // 添加类型按钮点击事件
    document.getElementById('add-type-btn').addEventListener('click', function () {
        // 重置表单（清空输入框和隐藏字段）
        document.getElementById('categoryForm').reset();
        // 设置隐藏字段为空（标识为添加操作）
        document.getElementById('categoryId').value = '';
        // 更改模态框标题
        document.getElementById('CategoryModalTitle').textContent = '添加新类型';
    });

  // 添加品牌按钮点击事件
    document.getElementById('add-brand-btn').addEventListener('click', function () {
        // 重置表单（清空输入框和隐藏字段）
        document.getElementById('brandForm').reset();
        // 设置隐藏字段为空（标识为添加操作）
        document.getElementById('brandId').value = '';
        // 更改模态框标题
        document.getElementById('BrandModalTitle').textContent = '添加新品牌';
    });

    // 为查看按钮添加事件
    document.querySelectorAll('.btn-outline-secondary').forEach(btn => {
        btn.addEventListener('click', function () {
            alert('查看详情功能将在这里实现');
        });
    });
});

 // 用户添加表单
function handleAddUserFormSubmit(e) {
    e.preventDefault();   // 阻止表单默认提交行为
    const userId = document.getElementById('userId').value;
    const username = document.getElementById('username').value.trim();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value.trim();
    const gender = document.getElementById('gender').value;
    //检查复选框的checked属性：
    const isAdminCheckbox = document.getElementById('isAdmin');
    const role = isAdminCheckbox.checked ? 1 : 0;

    // 声明邮箱正则表达式
    const emailReg = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;

    if (!username || !email || !password || !gender) {
        alert('请完整填写所有必填项！');
        return;
    } else if (username.length < 4 || username.length > 9) {
        alert("用户名长度不合法");
        return;
    } else if (!(emailReg.test(email))) {
        alert('邮箱格式错误');
        return;
    } else if (password.length < 6 || password.length > 12) {
        alert("密码长度不合法");
        return;
    }

    const userDate = {
        userId: userId,
        username: username,
        email: email,
        password: password,
        gender: gender,
        role: role,
    }

    sendAjaxPost(
        '/vehicle/admin/update_user/',
        userDate,
        function (response) {
            if (response.success) {
                alert(response.message);
               // 关闭模态框
                const modal = bootstrap.Modal.getInstance(document.getElementById('UserModal'));
                if (modal) modal.hide();
                // 刷新页面
                location.reload();
            } else {
                alert("添加失败: " + response.message);
            }
        },
        function () {                    // 请求失败回调
            alert("请求失败，请重试");
        }
    )
}

// 用户编辑按钮添加事件
function edit_user(userID){
    sendAjaxPost(
        "/vehicle/admin/get_user/",
        {userID: userID},
        function (response) {
            if(response.success){
                const user = response.userDate;

                // 填充表单数据
                document.getElementById('userId').value = user.id;
                document.getElementById('username').value = user.uname;
                document.getElementById('email').value = user.email;
                document.getElementById('password').value =user.password;
                document.getElementById('gender').value = user.gender;
                document.getElementById('isAdmin').checked = user.role === 1;

                 // 更改模态框标题
                document.getElementById('UserModalTitle').textContent = '编辑用户';

                 // 显示模态框
                const userModal = new bootstrap.Modal(document.getElementById('UserModal'));
                userModal.show();
            }else {
                alert('获取用户信息失败: ' + response.message)
            }
        },
        function() {
            alert('服务器错误，请稍后再试');
        }
    )
}

//颜色添加表单
function handleColorFormSubmit(e) {
    e.preventDefault();
    const colorId = document.getElementById('colorId').value;
    const colorName = document.getElementById('colorName').value.trim();
       if (!colorName) {
        alert('请完整填写必填项！');
        return;
    }
       const colorDate={
           colorId:colorId,
           colorName:colorName,
    }
    sendAjaxPost(
        '/vehicle/admin/update_color/',
        colorDate,
        function (response) {
            if (response.success) {
                alert(response.message);
               // 关闭模态框
                const modal = bootstrap.Modal.getInstance(document.getElementById('ColorModal'));
                if (modal) modal.hide();
                // 刷新页面
                window.location.href = `/vehicle/admin/index/?target=car-color-management`;
            } else {
                alert("添加失败: " + response.message);
            }
        },
        function () {                    // 请求失败回调
            alert("请求失败，请重试");
        }
    )
}

//颜色编辑按钮添加事件
function edit_color(colorId, colorName) {
    // 填充表单数据
    document.getElementById('colorId').value = colorId;
    document.getElementById('colorName').value = colorName;
    // 更改模态框标题
     document.getElementById('ColorModalTitle').textContent = '编辑颜色';

   // 显示模态框
    const ColorModal = new bootstrap.Modal(document.getElementById('ColorModal'));
    ColorModal.show();
}

// 类型添加表单
function handlecategoryFormSubmit(e) {
    e.preventDefault();
    const categoryId = document.getElementById('categoryId').value;
    const categoryName = document.getElementById('categoryName').value.trim();
       if (!categoryName) {
        alert('请完整填写必填项！');
        return;
    }
       const categoryDate={
           categoryId:categoryId,
           categoryName:categoryName,
    }
    sendAjaxPost(
        '/vehicle/admin/update_category/',
        categoryDate,
        function (response) {
            if (response.success) {
                alert(response.message);
               // 关闭模态框
                const modal = bootstrap.Modal.getInstance(document.getElementById('CategoryModal'));
                if (modal) modal.hide();
                window.location.href = `/vehicle/admin/index/?target=car-type-management`;
            } else {
                alert("添加失败: " + response.message);
            }
        },
        function () {                    // 请求失败回调
            alert("请求失败，请重试");
        }
    )
}

//类型编辑按钮添加事件
function edit_category(categoryId, categoryName) {
    // 填充表单数据
    document.getElementById('categoryId').value = categoryId;
    document.getElementById('categoryName').value = categoryName;
    // 更改模态框标题
     document.getElementById('CategoryModalTitle').textContent = '编辑类型';

   // 显示模态框
    const CategoryModal = new bootstrap.Modal(document.getElementById('CategoryModal'));
    CategoryModal.show();
}

// 品牌添加表单
function handlebrandFormSubmit(e) {
    e.preventDefault();
    const brandId = document.getElementById('brandId').value;
    const brandName = document.getElementById('brandName').value.trim();
       if (!brandName) {
        alert('请完整填写必填项！');
        return;
    }
       const brandDate={
           brandId:brandId,
           brandName:brandName,
    }
    sendAjaxPost(
        '/vehicle/admin/update_brand/',
        brandDate,
        function (response) {
            if (response.success) {
                alert(response.message);
               // 关闭模态框
                const modal = bootstrap.Modal.getInstance(document.getElementById('BrandModal'));
                if (modal) modal.hide();
                window.location.href = `/vehicle/admin/index/?target=car-brand-management`;
            } else {
                alert("添加失败: " + response.message);
            }
        },
        function () {                    // 请求失败回调
            alert("请求失败，请重试");
        }
    )
}

//品牌编辑按钮添加事件
function edit_brand(brandId, brandName) {
    // 填充表单数据
    document.getElementById('brandId').value = brandId;
    document.getElementById('brandName').value = brandName;
    // 更改模态框标题
     document.getElementById('BrandModalTitle').textContent = '编辑品牌';

   // 显示模态框
    const BrandModal = new bootstrap.Modal(document.getElementById('BrandModal'));
    BrandModal.show();
}

// 绑定用户删除
function delete_user(userID){
        if (!confirm('确定要删除这个用户吗?')) return;
        sendAjaxPost(
            "/vehicle/admin/delete_user/",
            {userID: userID},
            function (response) {
                if(response.success){
                    alert(response.message);
                    location.reload()
                }else {
                    alert("删除失败: " + response.message)
                }
            },
            function (){
                  alert("请求失败，请重试");
            }
        )
}

// 绑定颜色删除
function delete_color(colorId){
            if (!confirm('确定要删除这个颜色吗?')) return;
        sendAjaxPost(
            "/vehicle/admin/delete_color/",
            {colorId: colorId},
            function (response) {
                if(response.success){
                    alert(response.message);
                    window.location.href = `/vehicle/admin/index/?target=car-color-management`;
                }else {
                    alert("删除失败: " + response.message)
                }
            },
            function (){
                  alert("请求失败，请重试");
            }
        )
}

// 绑定类型删除
function delete_category(categoryId){
            if (!confirm('确定要删除这个类型吗?')) return;
        sendAjaxPost(
            "/vehicle/admin/delete_category/",
            {categoryId:categoryId},
            function (response) {
                if(response.success){
                    alert(response.message);
                    window.location.href = `/vehicle/admin/index/?target=car-type-management`;
                }else {
                    alert("删除失败: " + response.message)
                }
            },
            function (){
                  alert("请求失败，请重试");
            }
        )
}

// 绑定品牌删除
function delete_brand(brandId){
            if (!confirm('确定要删除这个品牌吗?')) return;
        sendAjaxPost(
            "/vehicle/admin/delete_brand/",
            {brandId:brandId},
            function (response) {
                if(response.success){
                    alert(response.message);
                    window.location.href = `/vehicle/admin/index/?target=car-brand-management`;
                }else {
                    alert("删除失败: " + response.message)
                }
            },
            function (){
                  alert("请求失败，请重试");
            }
        )
}

// 绑定汽车信息删除按钮点击事件
function delete_car_info(carID){
    console.log(carID);
        if (!confirm('确定要删除这个汽车吗?')) return;
        sendAjaxPost(
            "/vehicle/admin/delete_car_info/",
            {carID: carID},
            function (response) {
                if(response.success){
                    alert(response.message);
                    location.reload()
                }else {
                    alert("删除失败: " + response.message)
                }
            },
            function (){
                  alert("请求失败，请重试");
            }
        )
}

// 汽车信息编辑按钮

function edit_car_info(carID){
     window.location.href = `/vehicle/admin/to_add_car_info/?car_id=${carID}`;
}

// 订单查看详情按钮
function check_order_detail(order_id){
    window.location.href = `/vehicle/admin/order_detail/?order_id=${order_id}`;
}

//订单进行退款
function order_refund(order_id) {
    if (!confirm('确定要退款吗')) return;
    window.location.href = `/vehicle/admin/set_refund_order/?order_id=${order_id}&target=order-management`;
}

// 删除订单
function order_delete(order_id){
            if (!confirm('确定要删除这个订单吗?')) return;
        sendAjaxPost(
            "/vehicle/admin/order_delete/",
            {order_id:order_id},
            function (response) {
                if(response.success){
                    alert(response.message);
                    window.location.href = `/vehicle/admin/index/?target=order-management`;
                }else {
                    alert("删除订单失败: " + response.message)
                }
            },
            function (){
                  alert("请求失败，请重试");
            }
        )
}