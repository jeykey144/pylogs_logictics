// Call the dataTables jQuery plugin
$(document).ready(function () {
    var product_name_cn = '';

    const table = $('#dataTable').DataTable({
        columnDefs: [
            {
                orderable: false,
                targets: 0,
            }
        ],
        order: [[1, 'asc']],
    });

    $('#tableCheckAll').change(function () {
        var rows = table.rows().nodes();
        $(rows).toggleClass('selected', $(this).is(':checked'));
    });

    $('#dataTable').on('click', 'tr', function () {
        $(this).toggleClass('selected');
    });

    table.on('order.dt search.dt', function () {
        let i = 1;
        table
            .cells(null, 0, {search: 'applied', order: 'applied'})
            .every(function (cell) {
                this.data(i++);
            });
    })
        .draw();

    $('.order_print').click(function (event) {
        event.stopPropagation();
        event.preventDefault();

        order_id = $(this).attr('rel');

        window.open('/orders/print/?id=' + order_id.toString(), '_blank').focus();
        return;
    });

    $('#product_name_cn').blur(function(event) {
        let value = $(this).val()

        if (value && (value != product_name_cn)) {
            $.ajax({
                url: '/translate/?text=' + value,
                type: 'GET',
            })
                .done(function (json) {
                    if (json.code == 'success') {
                        if(json.data) {
                            $('#product_name_vi').val(json.data);
                        }
                    }
                })
                .fail(function () {
                   console.log(1);
                });
        }
        product_name_cn = value;
    });

    $('#frmCreate').submit(function (event) {
        let elem = $(this);
        let btn_elem = $('button[type=submit]');

        btn_elem.attr('disabled', 'disabled');
        event.stopPropagation();
        event.preventDefault();

        let data = elem.serialize();

        $.ajax({
            url: '/orders/cont/',
            type: 'POST',
            dataType: 'json',
            data: data
        })
            .done(function (json) {
                if (json.code == 'success') {
                    total_item = total_item + 1;
                    gross_weight = gross_weight + json.data.gross_weight;
                    $('#total_item').html($.number(total_item));
                    $('#gross_weight').html(gross_weight/1000);

                    let rowNode = table.row.add([
                        '',
                        json.data.customer_code,
                        json.data.tracking_code,
                        json.data.product_name_cn,
                        json.data.gross_weight/1000,
                        json.data.total_quantity,
                        json.data.total_amount,
                        json.data.description
                    ])
                        .draw()
                        .node();

                    $(rowNode).attr('rel', json.id)

                    $.notify("Thành công", "success");

                    $(':input', '#frmCreate')
                        .not(':button, :submit, :reset, :hidden')
                        .val('')
                        .prop('checked', false)
                        .prop('selected', false);

                    $( "input[name='customer_code']" ).trigger( "focus" );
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
});
