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

    function get_selected() {
        var list_id = [];
        table.rows().every(function (rowIdx, tableLoop, rowLoop) {
            var row = table.row(rowIdx).node();
            if ($(row).hasClass('selected')) list_id.push($(row).attr('rel'));
        });
        return list_id;
    }
});
