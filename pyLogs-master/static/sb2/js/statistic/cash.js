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
        data: [cash_in],
        borderWidth: 1
      },{
        label: 'Rút tiền',
        data: [cash_out],
        borderColor: '#FF6384',
        backgroundColor: '#FFB1C1',
    },{
        label: 'Dư tạm thời',
        data: [amount],
        borderColor: '#36A2EB',
        backgroundColor: '#9BD0F5',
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
});
