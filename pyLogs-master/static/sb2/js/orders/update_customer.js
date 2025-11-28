// Call the dataTables jQuery plugin
$(document).ready(function () {
    var total_item = 0;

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
    }).draw();

    $('#frmCreate').submit(function (event) {
        let elem = $(this);

        event.stopPropagation();
        event.preventDefault();

        let data = elem.serialize();

        $.ajax({
            url: '/orders/customer-update/',
            type: 'POST',
            dataType: 'json',
            data: data
        })
            .done(function (json) {
                if (json.code == 'success') {
                    total_item = total_item + 1;
                    $('#total_item').html($.number(total_item));

                    let rowNode = table.row.add([
                        '',
                        json.data.customer_code,
                        json.data.tracking_code
                    ])
                        .draw()
                        .node();

                    $.notify("Thành công", "success");

                    $( "input[name='tracking_code']" ).val('').trigger( "focus" );
                } else {
                    $.notify(json.message, "error");
                }
            })
            .fail(function () {
                $.notify('Server đang bận, xin thử lại.', "error");
            });
    });
});
