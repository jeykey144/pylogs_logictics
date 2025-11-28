$(document).ready(function () {
    var total_checked = 0;
    const table = $('#dataTable').DataTable({
        columnDefs: [
            {
                orderable: false,
                targets: 0,
            }
        ],
    });

    function update_total_checked() {
        $('#total_checked').html($.number(total_checked));
    }

    function update_total_item() {
        $('#total_item').html($.number(total_item));
    }

    $('#dataTable').on('click', '.remove-item', function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let row = $(this).parents('tr');

        if(row.hasClass('selected')) {
            total_checked -= 1;
            update_total_checked();
        }

        total_item -= 1;
        update_total_item()

        table.row(row).remove().draw();

        return true;
    });

    $('#tableCheckAll').change(function () {
        var rows = table.rows().nodes();
        $(rows).toggleClass('selected', $(this).is(':checked'));

        if ($(this).is(':checked')) {
            total_checked = total_item;
            update_total_checked();
        } else {
            total_checked = 0;
            update_total_checked();
        }
    });

    $('#dataTable').on('click', 'tr', function () {
        $(this).toggleClass('selected');

        if ($(this).hasClass('selected')) {
            total_checked += 1;
        } else {
            total_checked -= 1;
        }
        update_total_checked();
    });

    function set_selected(tracking_code) {
        let is_exits = false;
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            var row = table.row(rowIdx).node();
            if($(row).attr('tracking_data') == tracking_code) {
                $(row).addClass('selected')
                is_exits = true;
            }
        });

        if (is_exits) {
            total_checked += 1;
            update_total_checked();
            $.notify("Thành công", "success");
        } else {
            $.notify("Không tìm thấy kiện này", "error");
        }

        return true;
    }

    function get_selected() {
        var list_id = [];
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            var row = table.row(rowIdx).node();
            if ($(row).hasClass('selected')) list_id.push($(row).attr('rel'));
        });
        return list_id;
    }

    $('#frmCreate').submit(function (event) {
        let elem = $(this);

        event.stopPropagation();
        event.preventDefault();

        let tracking_code = $('input[name="tracking_code"]').val();

        set_data = set_selected(tracking_code);

        $('input[name="tracking_code"]').val('');

        return set_data;
    });

    $('#export_all').click(function (event) {
        let elem = $(this);

        event.stopPropagation();
        event.preventDefault();

        elem.attr('disabled', 'disabled');

        var list_id = get_selected();
        if (list_id.length === 0) {
            $.notify("Chưa có kiện nào được chọn, Bạn phải scan kiện hàng trong danh sách bên dưới.", "warning");
            elem.removeAttr('disabled');
            return;
        }

        $.ajax({
            url: '/official-goods/to-deliver-modal/?list_id=' + list_id.toString(),
            type: 'GET',
            dataType: 'json'
        })
        .done(function(json) {
            if(json.code == 'success'){
                $('#ToDeliverModal').html(json.html).modal('show');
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

    $('#ToDeliverModal').on('show.bs.modal', function(event) {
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

        $('#frmCreateDeliver').submit(function (event) {
            let elem = $(this);
            let btn_elem = $('#frmCreateDeliver button[type=submit]');

            btn_elem.attr('disabled', 'disabled');
            event.stopPropagation();
            event.preventDefault();

            let data = elem.serialize();

            $.ajax({
                url: '/official-goods/to-deliver/',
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
});
