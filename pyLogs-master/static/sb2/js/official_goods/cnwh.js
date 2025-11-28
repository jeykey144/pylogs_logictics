// Call the dataTables jQuery plugin
$(document).ready(function () {
    var total_item = 0;
    var gross_weight = 0;
    var total_volume = 0;
    var TrackingCodeList = [];

    var csrf_token = $('input[name="csrfmiddlewaretoken"]').val();

    const table = $('#dataTable').DataTable({
        columnDefs: [
            {
                orderable: false,
                targets: 0,
            },
            {
                data: null,
                defaultContent: '<a href="javascript:;" class="text-danger remove-item"><i class="fas fa-trash-alt"></i>Xoá</a>',
                targets: -1
            }
        ],
        order: [[1, 'asc']],
    });

    $('#tableCheckAll').change(function () {
        var rows = table.rows().nodes();
        $(rows).toggleClass('selected', $(this).is(':checked'));
    });

    $('#dataTable tbody').on('click', 'tr', function () {
        $(this).toggleClass('selected');
    });

    $('#dataTable tbody').on('click', '.remove-item', function () {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let row = $(this).parents('tr');

        // xoá khỏi list
        let weight = String(table.row(row).data()[2]).replace(",", "");
        let volume = String(table.row(row).data()[3]).replace(",", "");

        table.row(row).remove().draw();

        gross_weight -= parseInt(weight)*1000;
        total_volume -= parseInt(volume);
        total_item -= 1;

        let order_id = row.attr('rel');
        TrackingCodeList = TrackingCodeList.filter(k => k != order_id);

        $('#total_item').html($.number(total_item));
        $('#gross_weight').html($.number(gross_weight/1000));
        $('#total_volume').html($.number(total_volume));
        return true;
    });

    table.on('order.dt search.dt', function () {
        let i = 1;
        table
            .cells(null, 0, {search: 'applied', order: 'applied'})
            .every(function (cell) {
                this.data(i++);
            });
    }).draw();

    function get_selected() {
        var list_id = [];
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            var row = table.row(rowIdx).node();
            if ($(row).hasClass('selected')) list_id.push($(row).attr('rel'));
        });
        return list_id;
    }

    function add_data(data) {
        if (!TrackingCodeList.includes(data.id)) {
            // Chưa có trong list
            total_item = total_item + 1;
            gross_weight += parseInt(data.gross_weight);
            total_volume += parseInt(data.volume);

            $('#total_item').html($.number(total_item));
            $('#gross_weight').html($.number(gross_weight/1000));
            $('#total_volume').html($.number(total_volume));

            let rowNode = table.row.add([
                '',
                data.tracking_code,
                data.gross_weight/1000,
                data.volume,
                data.status_name,
                data.description,
            ])
            .draw()
            .node();
            $(rowNode).attr('rel', data.id);
            TrackingCodeList.push(data.id);
        }
    }

    function renew(data) {
        $.ajax({
            url: '/official-goods/create-cnwh/',
            type: 'POST',
            dataType: 'json',
            data: data
        })
        .done(function (json) {
            if (json.code == 'success') {
                add_data(json.data);
                $.notify("Thành công", "success");
                $( "input[name='tracking_code']" ).val('').trigger( "focus" );
            } else {
                $.notify(json.message, "error");
            }
        })
        .fail(function () {
            $.notify('Server đang bận, xin thử lại.', "error");
        });
    }

    $('#frmCreate').submit(function (event) {
        let elem = $(this);

        event.stopPropagation();
        event.preventDefault();

        let data = elem.serialize();

        $.ajax({
            url: '/official-goods/imported-cnwh/',
            type: 'POST',
            dataType: 'json',
            data: data
        })
        .done(function (json) {
            if (json.code == 'success') {
                add_data(json.data);
                $.notify("Thành công", "success");
                $( "input[name='tracking_code']" ).val('').trigger( "focus" );
            } else if(json.code == 'not_exists') {
                if (confirm('Bưu kiện chưa được khai thông tin, bạn có muốn nhập kho hay không?') == true) {
                    renew(data);
                }
            } else if(json.code == 'cancelled') {
                if (confirm('Bưu kiện này đã hủy, bạn có muốn nhập kho hay không?') == true) {
                    add_data(json.data);
                    $.notify("Thành công", "success");
                    $( "input[name='tracking_code']" ).val('').trigger( "focus" );
                }
            } else {
                $.notify(json.message, "error");
            }
        })
        .fail(function () {
            $.notify('Server đang bận, xin thử lại.', "error");
        });
    });

    $('#imported-cnwh').click(function (event) {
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
                url: '/official-goods/update-cnwh/',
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
    });
});
