// 添加对比车辆
function addCompare(car_id) {
            sendAjaxPost(
                "/vehicle/user/to_compare/",
                {car_id:car_id},
                function(response) {
                    if (response.success) {
                        window.location.reload();  // 刷新页面
                    }else {
                         alert(response.message);
                    }
                },
                 function() {
                    alert('请求失败，请重试');
                }
            )
}

// 移除对比车辆
function removeCompare(car_id) {
            sendAjaxPost(
                "/vehicle/user/delete_from_compare/",
                {car_id:car_id},
                function(response) {
                    if (response.success) {
                         window.location.reload(); // 刷新页面显示新状态
                    }else {
                         alert("删除失败: " + response.message);
                    }
                },
                 function() {
                    alert('请求失败，请重试');
                }
            )
}