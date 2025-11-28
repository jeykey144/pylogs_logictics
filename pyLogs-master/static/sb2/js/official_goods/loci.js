$(document).ready(function () {
    var csrf_token = $('input[name="csrfmiddlewaretoken"]').val();

    $('#from_date').datetimepicker({
        "allowInputToggle": true,
        "showClose": true,
        "showClear": true,
        "showTodayButton": true,
        "format": "YYYY/MM/DD HH:mm:ss",
    });

    $('#to_date').datetimepicker({
        "allowInputToggle": true,
        "showClose": true,
        "showClear": true,
        "showTodayButton": true,
        "format": "YYYY/MM/DD HH:mm:ss",
    });

    const table = $('#dataTable').DataTable({
        columnDefs: [
            {
                orderable: true,
                targets: 0,
            }
        ],
        order: [[0, 'desc']],
    });

    table.$('td .editable').editable({
        url: '/official-goods/loci/',
        ajaxOptions: {
            type: 'POST',
            dataType: 'json',
            beforeSend: function(xhr) {
                xhr.setRequestHeader("X-CSRFToken", csrf_token);
            }
        },
        params: function (params) {
            params['customer_code'] = params['value'];
            return params;
        },
        success: function(response, newValue) {
            if (response.code == 'success') {
                $.notify("Thành công", "success");
                return true;
            } else {
                $.notify(response.message, "error");
                return false;
            }
        },
        error: function(response, newValue) {
            $.notify('Server đang bận, xin thử lại.', "error");
            return false;
        }
    });
});
