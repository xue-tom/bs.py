// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function () {
    const addCarForm =document.getElementById('addCarForm');
    if (addCarForm) {
        addCarForm.addEventListener('submit',handleaddCarFormSubmint)
    }

})

function handleaddCarFormSubmint (e) {
    e.preventDefault();  // 阻止表单默认提交行为
    const car_name = document.getElementById("carName").value.trim();
    const engineType = document.getElementById("engineType").value.trim();
    const releaseYear = document.getElementById("releaseYear").value.trim();
    const category = document.getElementById("category").value;
    const price = document.getElementById("price").value.trim();
    const carColor = document.getElementById("carColor").value;
    const brand = document.getElementById("carBrand").value;
    const seat = document.getElementById("seat").value.trim();
    const transmission_type = document.getElementById("transmission_type").value;
    const breaking100_seconds = document.getElementById("breaking100_seconds").value.trim();
    const description = document.getElementById("description").value.trim();

    const carImage = document.getElementById("carImage").files[0]; // 获取文件对象

    if (!car_name || !price || !carColor || !brand || !category ) {
        alert('请完整填写所有必填项！');
        return;
    }

    //获取汽车id,判断添加还是编辑
    const car_id = document.getElementById("carID").value;
    let car_info_path = "";

    if (car_id) {   //编辑
       car_info_path= "/vehicle/admin/edit_car_info/";
    }else {    //添加
        car_info_path= "/vehicle/admin/add_car_info/";
        if (!carImage) {
             alert('请完上传图片！');
        return;
        }
    }

    // 使用FormData收集表单数据（支持文件上传）
    const formData = new FormData();
    formData.append("car_id", car_id);
    formData.append('car_name', car_name);
    formData.append('engineType', engineType);
    formData.append('releaseYear', releaseYear);
    formData.append('category', category);
    formData.append('price', price);
    formData.append('carColor', carColor);
    formData.append('brand', brand);
    formData.append('seat',seat);
    formData.append('transmission_type',transmission_type);
    formData.append('breaking100_seconds', breaking100_seconds);
    formData.append('description',description);

     // 只有存在文件时才添加
    if (carImage) {
        formData.append('carImage', carImage);
}
   sendAjaxPost2(
        car_info_path,
        formData,
       function(response) {            // 请求成功回调
            if (response.success) {
                alert(response.message);
                window.location.href = '/vehicle/admin/index/?target=car-info-management';
            } else {
                alert("添加汽车信息失败: " + response.message);
            }
        },
        function() {
            alert("请求失败，请重试");
        }
   )
}

