$(document).ready(function () {
    const table = $('#dataTable').DataTable({
        columnDefs: [
            {
                orderable: false,
                targets: 0,
            }
        ],
        order: [[1, 'asc']],
    });

    $(".currency").on("input", function(){
            let value = $(this).val();

            // bỏ ký tự không phải số
            value = value.replace(/\D/g, "");

            if(value === ""){
                $(this).val("");
                return;
            }

            // format VNĐ
            let formatted = new Intl.NumberFormat("vi-VN").format(value);
            $(this).val(formatted);
        });

    table.on('order.dt search.dt', function () {
        let i = 1;
        table
            .cells(null, 0, {search: 'applied', order: 'applied'})
            .every(function (cell) {
                this.data(i++);
            });
    }).draw();

    $('#frmUpdate').submit(function (event) {
        let elem = $(this);
        let btn_elem = $('button[type=submit]');

        btn_elem.attr('disabled', 'disabled');
        event.stopPropagation();
        event.preventDefault();

        let data = elem.serialize();

        $.ajax({
            url: '/invoice/official-goods',
            type: 'POST',
            dataType: 'json',
            data: data
        })
            .done(function (json) {
                if (json.code == 'success') {
                    $.notify("Thành công", "success");
                    setTimeout(location.reload(), 2000);
                } else {
                    $.notify(json.message, "error");
                }
                btn_elem.removeAttr('disabled');
            })
            .fail(function () {
                $.notify('Server đang bận, xin thử lại.', "error");
                btn_elem.removeAttr('disabled');
            });
    });

    $('#dataTable').on('click', '.remove-item', function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let order_id = $(this).attr('rel');
        let row = $(this).parents('tr');

        elem.attr('disabled', 'disabled');

        if (confirm('Bạn chắc chắn muốn xoá bưu kiện đã chọn') == true) {
            $.ajax({
                url: '/invoice/official-goods-order-delete/' + order_id + '/?invoice_id=' + invoice_id,
                type: 'DELETE',
                dataType: 'json',
                beforeSend: function(xhr) {
                    xhr.setRequestHeader("X-CSRFToken", csrf_token);
                }
            })
                .done(function (json) {
                    if (json.code == 'success') {
                        $.notify("Thành công", "success");
                        setTimeout(location.reload(), 1000);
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

    $('#frmAdd').submit(function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);

        if (confirm('Bạn chắc chắn muốn thêm bưu kiện này') == true) {
            let data = elem.serialize();

            $.ajax({
                url: '/invoice/official-goods-order-add/',
                type: 'POST',
                dataType: 'json',
                data: data
            })
            .done(function (json) {
                if (json.code == 'success') {
                    $.notify("Thành công", "success");
                    setTimeout(location.reload(), 1000);
                } else {
                    $.notify(json.message, "error");
                }
            })
            .fail(function () {
                $.notify('Server đang bận, xin thử lại.', "error");
           });
        }

        return true;
    });

});
