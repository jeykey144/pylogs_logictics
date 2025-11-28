$(document).ready(function () {
    const ctx = document.getElementById('myAreaChart');

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: [''],
      datasets: [{
        label: 'Bằng 0',
        data: [data1],
        borderWidth: 1
      },{
        label: 'Lớn hơn 0',
        data: [data2],
        borderColor: '#FF6384',
        backgroundColor: '#FFB1C1',
    },{
        label: '1 triệu - 5 triệu',
        data: [data3],
        borderColor: '#36A2EB',
        backgroundColor: '#9BD0F5',
    },{
        label: 'Lớn hơn 10 triệu',
        data: [data4],
        borderColor: '#36A2EB',
        backgroundColor: '#4c09e8',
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
});
