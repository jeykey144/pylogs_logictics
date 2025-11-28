$(document).ready(function () {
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

    const ctx = document.getElementById('myAreaChart');

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: [''],
      datasets: [{
        label: 'Nạp tiền',
        data: [data[1]],
        borderWidth: 1
      },{
        label: 'Rút tiền',
        data: [data[2]],
        borderColor: '#FF6384',
        backgroundColor: '#FFB1C1',
    },{
        label: 'Thanh toán hoá đơn',
        data: [data[3]],
        borderColor: '#36A2EB',
        backgroundColor: '#9BD0F5',
    },{
        label: 'Đặt cọc',
        data: [data[4]],
        borderColor: '#36A2EB',
        backgroundColor: '#3c5241',
    },{
        label: 'Nhận tiền khiếu nại',
        data: [data[5]],
        borderColor: '#36A2EB',
        backgroundColor: '#3c6c80',
    },{
        label: 'Thanh toán hộ',
        data: [data[6]],
        borderColor: '#36A2EB',
        backgroundColor: '#793c80',
    },{
        label: 'Nhận lại tiền vận chuyển hộ',
        data: [data[7]],
        borderColor: '#36A2EB',
        backgroundColor: '#6b0a41',
    }]
    },
    options: {
      scales: {
        y: {
          beginAtZero: true
        }
      }
    }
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

    table.on('order.dt search.dt', function () {
        let i = 1;
        table
            .cells(null, 0, {search: 'applied', order: 'applied'})
            .every(function (cell) {
                this.data(i++);
            });
    }).draw();
});
