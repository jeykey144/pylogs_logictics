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
        order: [[0, 'desc']],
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
                    setTimeout(location.reload(), 4000);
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

    function get_selected() {
        var list_id = [];
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            var row = table.row(rowIdx).node();
            if ($(row).hasClass('selected')) list_id.push($(row).attr('rel'));
        });
        return list_id;
    }

    $('#export_excel').click(function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        elem.attr('disabled', 'disabled');

        var list_id = get_selected();
        window.open('/official-goods/export/?list_id=' + list_id.toString() + '&'+ $('#frmCreate').serialize(), '_blank');

        elem.removeAttr('disabled');
    });
});
