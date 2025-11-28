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
        order: [[0, 'desc']],
    });

    $('#tableCheckAll').change(function () {
        var rows = table.rows().nodes();
        $(rows).toggleClass('selected', $(this).is(':checked'));
    });

    $('#dataTable').on('click', 'tr', function () {
        $(this).toggleClass('selected');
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
            $.notify("Bạn phải chọn bưu kiện trước khi thực hiện thao tác.", "warning");
            elem.removeAttr('disabled');
            return;
        }

        window.open('/official-goods/print/?id=' + list_id.toString(), '_blank').focus();

        elem.removeAttr('disabled');
        return;
    });

    $('#orders_export').click(function (event) {
        event.stopPropagation();
        event.preventDefault();

        let elem = $(this);
        elem.attr('disabled', 'disabled');

        var list_id = get_selected();

        if (list_id.length === 0) {
            $.notify("Bạn phải chọn bưu kiện trước khi thực hiện thao tác.", "warning");
            elem.removeAttr('disabled');
            return;
        }

        if (confirm('Bạn chắc chắn muốn cập nhật trạng thái các kiện hàng đã chọn') == true) {
            $.ajax({
                url: '/official-goods/update-exported-cnwh/',
                type: 'POST',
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

        return;
    })

     $('#dataTable').on('click', '.remove-item', function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let order_id = $(this).attr('rel');
        let row = $(this).parents('tr');

        elem.attr('disabled', 'disabled');

        if (confirm('Bạn chắc chắn muốn xoá kiện hàng đã chọn') == true) {
            $.ajax({
                url: '/official-goods/delete/' + order_id +'/',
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

    $('#dataTable').on('click', '.edit-item', function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let order_id = $(this).attr('rel');
        let row = $(this).parents('tr');

        elem.attr('disabled', 'disabled');

        $.ajax({
            url: '/official-goods/get-cnwh-modal/?order_id=' + order_id,
            type: 'GET',
            dataType: 'json'
        })
        .done(function(json) {
            if(json.code == 'success'){
                $('#EditOfficialGoodsModal').html(json.html).modal('show');
            }else{
                $.notify(json.message, "error");
            }
            elem.removeAttr('disabled');
        })
        .fail(function() {
            $.notify('Server đang bận, xin thử lại.', "error");
            elem.removeAttr('disabled');
        });
        return true;
    });

    table.$('td .editable').editable({
        url: '/official-goods/list-cnwh-update/',
        ajaxOptions: {
            type: 'POST',
            dataType: 'json',
            beforeSend: function(xhr) {
                xhr.setRequestHeader("X-CSRFToken", csrf_token);
            }
        },
        params: function (params) {
            params[params['name']] = params['value'];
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

    $('#EditOfficialGoodsModal').on('show.bs.modal', function(event) {
        $('#frmCNWHUpdate').submit(function (event) {
            let elem = $(this);
            let btn_elem = $('#frmCNWHUpdate button[type=submit]');

            btn_elem.attr('disabled', 'disabled');
            event.stopPropagation();
            event.preventDefault();

            let data = elem.serialize();

            $.ajax({
                url: '/official-goods/update-cnwh-modal/',
                type: 'POST',
                dataType: 'json',
                data: data
            })
            .done(function (json) {
                if (json.code == 'success') {
                    $.notify("Thành công", "success");
//                    setTimeout(location.reload(), 4000);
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

    $('#export_excel').click(function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        elem.attr('disabled', 'disabled');

        var list_id = get_selected();

        window.open('/official-goods/cnwh-export/?list_id=' + list_id.toString() + '&'+ $('#frmCreate').serialize(), '_blank');

        elem.removeAttr('disabled');
    });
});
