$(document).ready(function () {
    var total_item = 0;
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
        order: [[1, 'asc']],
    });

    function update_total_item() {
        $('#total_item').html($.number(total_item));
    }

    function sum_total_item() {
        total_item = 0;
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            total_item += 1;
        });

        update_total_item();
    }

    $('#tableCheckAll').change(function () {
        var rows = table.rows().nodes();
        $(rows).toggleClass('selected', $(this).is(':checked'));

        if ($(this).is(':checked')) {
            sum_total_item();
        } else {
            total_item = 0;
            update_total_item();
        }
    });

    $('#dataTable').on('click', 'tr', function () {
        $(this).toggleClass('selected');

        if ($(this).hasClass('selected')) {
            total_item += 1;
        } else {
            total_item -= 1;
        }
        update_total_item();
    });

    $('#dataTable').on('click', '.remove-item', function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let bag_id = $(this).attr('rel');
        let row = $(this).parents('tr');

        elem.attr('disabled', 'disabled');

        if (confirm('Bạn chắc chắn muốn xoá các bao hàng đã chọn') == true) {
            $.ajax({
                url: '/bags/delete/' + bag_id + '/',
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

    function get_selected() {
        var list_id = [];
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            var row = table.row(rowIdx).node();
            if ($(row).hasClass('selected')) list_id.push($(row).attr('rel'));
        });
        return list_id;
    }

    $('#orders_print').click(function (event) {
        event.stopPropagation();
        event.preventDefault();

        let elem = $(this);
        elem.attr('disabled', 'disabled');

        var list_id = get_selected();

        if (list_id.length === 0) {
            $.notify("Bạn phải chọn bao hàng trước khi thực hiện thao tác.", "warning");
            elem.removeAttr('disabled');
            return;
        }

        window.open('/orders/print/?bag_id=' + list_id.toString(), '_blank').focus();

        elem.removeAttr('disabled');
        return;
    });

    $('#bags_print').click(function (event) {
        event.stopPropagation();
        event.preventDefault();

        let elem = $(this);
        elem.attr('disabled', 'disabled');

        var list_id = get_selected();

        if (list_id.length === 0) {
            $.notify("Bạn phải chọn bao hàng trước khi thực hiện thao tác.", "warning");
            elem.removeAttr('disabled');
            return;
        }

        window.open('/bags/print/?bag_id=' + list_id.toString(), '_blank').focus();

        elem.removeAttr('disabled');
        return;
    });

    $('.bag_print').click(function (event) {
        event.stopPropagation();
        event.preventDefault();

        order_id = $(this).attr('rel');

        window.open('/bags/print/?bag_id=' + order_id.toString(), '_blank').focus();
        return;
    });

    $('.update_status').click(function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let status = elem.attr('rel');

        elem.attr('disabled', 'disabled');

        var list_id = get_selected();

        if (list_id.length === 0) {
            $.notify("Bạn phải chọn bao hàng trước khi thực hiện thao tác.", "warning");
            elem.removeAttr('disabled');
            return;
        }

        if (confirm('Bạn chắc chắn muốn cập nhật trạng thái các bao hàng đã chọn') == true) {
            $.ajax({
                url: '/bags/updates/' + status + '/',
                type: 'PUT',
                dataType: 'json',
                beforeSend: function(xhr) {
                    xhr.setRequestHeader("X-CSRFToken", csrf_token);
                },
                data: {
                    'data': list_id.toString(),
                }
            })
                .done(function (json) {
                    if (json.code == 'success') {
                        $.notify("Thành công", "success");
                        elem.removeAttr('disabled');
                        location.reload();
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

    $('#export_excel').click(function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        elem.attr('disabled', 'disabled');

        window.open('/bags/export/?'+ $('#frmCreate').serialize(), '_blank');

        elem.removeAttr('disabled');
    });
});
