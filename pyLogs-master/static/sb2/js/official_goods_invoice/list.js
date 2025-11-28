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
                orderable: false,
                targets: 0,
            }
        ],
        order: [[1, 'desc']],
    });

    table.on('order.dt search.dt', function () {
        let i = 1;
        table
            .cells(null, 0, {search: 'applied', order: 'applied'})
            .every(function (cell) {
                this.data(i++);
            });
    }).draw();

    $('#dataTable').on('click', '.remove-item', function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let invoice_id = $(this).attr('rel');
        let row = $(this).parents('tr');

        elem.attr('disabled', 'disabled');

        if (confirm('Bạn chắc chắn muốn xoá phiếu xuất kho đã chọn') == true) {
            $.ajax({
                url: '/invoice/official-goods-invoice-delete/' + invoice_id + '/',
                type: 'DELETE',
                dataType: 'json',
                beforeSend: function(xhr) {
                    xhr.setRequestHeader("X-CSRFToken", csrf_token);
                }
            })
                .done(function (json) {
                    if (json.code == 'success') {
                        $.notify("Thành công", "success");
                        table.row(row).remove().draw();
                    } else {
                        $.notify(json.message, "error");
                        elem.removeAttr('disabled');
                    }
                })
                .fail(function () {
                    $.notify('Server đang bận, xin thử lại.', "error");
                    elem.removeAttr('disabled');
                });
        } else {
            elem.removeAttr('disabled');
        }
        return true;
    });

    $('.payment-item').click(function (event) {
        let elem = $(this);
        let invoice_id = $(this).attr('rel');


        event.stopPropagation();
        event.preventDefault();

        elem.attr('disabled', 'disabled');

        $.ajax({
            url: '/invoice/official-goods-get-modal/' + invoice_id + '/',
            type: 'GET',
            dataType: 'json'
        })
        .done(function(json) {
            if(json.code == 'success'){
                $('#PaymentModal').html(json.html).modal('show');
            }else{
                $.notify(json.message, "error");
            }
            elem.removeAttr('disabled');
        })
        .fail(function() {
            $.notify('Server đang bận, xin thử lại.', "error");
            elem.removeAttr('disabled');
        });
    });

    $('#PaymentModal').on('show.bs.modal', function(event) {
        $('#frmPaymentCreate').submit(function (event) {
            let elem = $(this);
            let btn_elem = $('#frmPaymentCreate button[type=submit]');

            btn_elem.attr('disabled', 'disabled');
            event.stopPropagation();
            event.preventDefault();

            let data = elem.serialize();

            $.ajax({
                url: '/invoice/official-goods-update-modal/',
                type: 'POST',
                dataType: 'json',
                data: data
            })
            .done(function (json) {
                if (json.code == 'success') {
                    $.notify("Thành công", "success");
                    setTimeout(location.reload(), 2000);
                } else {
                    btn_elem.removeAttr('disabled');
                    $.notify(json.message, "error");
                }
            })
            .fail(function () {
                $.notify('Server đang bận, xin thử lại.', "error");
                btn_elem.removeAttr('disabled');
            });
        });
    });
});
