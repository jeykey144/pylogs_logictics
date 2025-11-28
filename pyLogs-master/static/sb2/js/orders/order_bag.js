// Call the dataTables jQuery plugin
$(document).ready(function () {
    var gross_weight = 0;
    var total_quantity = 0;
    var csrf_token = $('input[name="csrfmiddlewaretoken"]').val();

    const table = $('#dataTable').DataTable({
        columnDefs: [
            {
                orderable: false,
                targets: 0,
            }
        ],
        order: [[1, 'asc']],
    });
    table.column(8).visible(false);

    function update_gross_weight() {
        $('#gross_weight').html(gross_weight/1000);
        $('input[name="gross_weight"]').val(gross_weight/1000);
    }

    function update_total_quantity() {
        $('input[name="total_quantity"]').val(total_quantity);
    }

    function sum_gross_weight() {
        gross_weight = 0;
        total_quantity = 0;
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            var data = this.data();

            let quantity = data[8].replace(",", "");


            if (data[6]) {
                let weight = data[6].replace(",", "")*1000;
                gross_weight += parseInt(weight);
            }
            if (data[8]) {
                let quantity = data[8].replace(",", "");
                total_quantity += parseInt(quantity);
            }

            // ... do something with data(), or this.node(), etc
        });

        update_gross_weight();
        update_total_quantity();
    }

    function get_selected() {
        var list_id = [];
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            var row = table.row(rowIdx).node();
            if ($(row).hasClass('selected')) list_id.push($(row).attr('rel'));
        });
        return list_id;
    }

    function remove_selected() {
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            var row = table.row(rowIdx).node();
            if ($(row).hasClass('selected')) {
                table.row(rowIdx).remove().draw();
            }
        });
    }

    $('#tableCheckAll').change(function () {
        var rows = table.rows().nodes();
        $(rows).toggleClass('selected', $(this).is(':checked'));

        if ($(this).is(':checked')) {
            sum_gross_weight();
        } else {
            gross_weight = 0;
            total_quantity = 0;
            update_gross_weight();
            update_total_quantity();
        }
    });

    $('#dataTable').on('click', 'tr', function () {
        $(this).toggleClass('selected');
        let weight = table.row(this).data()[6].replace(",", "");
        let quantity = table.row(this).data()[8].replace(",", "");

        if ($(this).hasClass('selected')) {
            gross_weight += parseInt(weight*1000);
            total_quantity += parseInt(quantity);
        } else {
            gross_weight -= parseInt(weight*1000);
            total_quantity -= parseInt(quantity);
        }
        update_gross_weight();
        update_total_quantity();
    });

    table.on('order.dt search.dt', function () {
        let i = 1;
        table
            .cells(null, 0, {search: 'applied', order: 'applied'})
            .every(function (cell) {
                this.data(i++);
            });
    }).draw();

//    Xoá kiện
    $('#delete_item').click(function (event) {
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

        if (confirm('Bạn chắc chắn muốn xoá các bưu kiện đã chọn') == true) {
            $.ajax({
                url: '/orders/orders-delete/',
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
                        remove_selected();
                    } else {
                        $.notify(json.message, "error");
                    }

                    elem.removeAttr('disabled');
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

    $('.order_print').click(function (event) {
        event.stopPropagation();
        event.preventDefault();

        order_id = $(this).attr('rel');

        window.open('/orders/print/?id=' + order_id.toString(), '_blank').focus();
        return;
    });

//    Đóng bao
    $('#frmCreate').submit(function (event) {
        let elem = $(this);
        elem.attr('disabled', 'disabled');
        event.stopPropagation();
        event.preventDefault();

        let data = elem.serialize();

        var list_id = get_selected();

        if (list_id.length === 0) {
            $.notify("Bạn phải chọn bưu kiện trước khi thực hiện thao tác.", "warning");
            elem.removeAttr('disabled');
            return;
        }

        if (confirm('Bạn chắc chắn muốn đóng bao các bưu kiện đã chọn') == true) {
            $.ajax({
            url: '/bags/',
            type: 'POST',
            dataType: 'json',
            data: data + '&list_id=' + list_id.toString()
        })
            .done(function (json) {
                if (json.code == 'success') {
                    $.notify("Thành công", "success");
                    remove_selected();
                } else {
                    $.notify(json.message, "error");
                }
                elem.removeAttr('disabled');
            })
            .fail(function () {
                $.notify('Server đang bận, xin thử lại.', "error");
                elem.removeAttr('disabled');
            });
        }
    });
});
