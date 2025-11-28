$(document).ready(function () {
//    var csrf_token = $('input[name="csrfmiddlewaretoken"]').val();

    const table = $('#dataTable').DataTable({
        columnDefs: [
            {
                orderable: false,
                targets: 0,
            }
        ],
        order: [[1, 'asc']],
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
        let bag_id = btn_elem.attr('rel');

        $.ajax({
            url: '/bags/update/',
            type: 'POST',
            dataType: 'json',
            data: data + '&bag_id=' + bag_id
        })
            .done(function (json) {
                if (json.code == 'success') {
                    $.notify("Thành công", "success");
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
