// 获取CSRF令牌,优先从cookie中获取，其次从表单字段中获取
function getCsrfToken() {
    // 从cookie中获取 (Django默认使用'csrftoken')
    let tokenValue = null;
    if (document.cookie) {m
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.startsWith('csrftoken=')) {
                tokenValue = decodeURIComponent(cookie.substring('csrftoken='.length));
                break;
            }
        }
    }

    // 2. 如果cookie中没有，尝试从表单字段获取
    if (!tokenValue) {
        const csrfElement = document.querySelector('[name=csrfmiddlewaretoken]');
        if (csrfElement) {
            tokenValue = csrfElement.value;
        }
    }

    return tokenValue;
}


// 通用的Ajax POST请求封装，支持csrf token
function sendAjaxPost(url, data, successCallback, errorCallback) {
    const csrfToken = getCsrfToken();
    $.ajax({
        url: url,
        type: 'POST',
        data: data,
        dataType: 'json',
        headers: {'X-CSRFToken': csrfToken},
        success: successCallback,
        error: errorCallback
    });
}

// 通用的Ajax POST请求封装，支持csrf token
function sendAjaxPost2(url, data, successCallback, errorCallback) {
    const csrfToken = getCsrfToken();
    $.ajax({
        url: url,
        type: 'POST',
        data: data,
        dataType: 'json',
        headers: {'X-CSRFToken': csrfToken},
        processData: false, // 阻止jQuery自动处理数据
        contentType: false, // 阻止jQuery设置Content-Type，让浏览器自动设置multipart/form-data
        success: successCallback,
        error: errorCallback
    });
}
