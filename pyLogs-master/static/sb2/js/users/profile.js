// // Call the dataTables jQuery plugin
// $(document).ready(function () {
//     $('#birthday').datetimepicker({
//         "allowInputToggle": true,
//         "showClose": true,
//         "showClear": true,
//         "showTodayButton": true,
//         "format": "DD/MM/YYYY",
//     });

//     $('#frmUpdate').submit(function (event) {
//         let elem = $(this);
//         let btn_elem = $('button[type=submit]');

//         btn_elem.attr('disabled', 'disabled');
//         event.stopPropagation();
//         event.preventDefault();

//         let data = elem.serialize();

//         $.ajax({
//             url: '/auth/profile/?type=1',
//             type: 'POST',
//             dataType: 'json',
//             data: data
//         })
//         .done(function (json) {
//             if (json.code == 'success') {
//                 $.notify("Thành công", "success");
//             } else {
//                 btn_elem.removeAttr('disabled');
//                 $.notify(json.message, "error");
//             }
//         })
//         .fail(function () {
//             $.notify('Server đang bận, xin thử lại.', "error");
//             btn_elem.removeAttr('disabled');
//         });
//     });

//     $('#frmChangePassword').submit(function (event) {
//         let elem = $(this);
//         let btn_elem = $('button[type=submit]');

//         btn_elem.attr('disabled', 'disabled');
//         event.stopPropagation();
//         event.preventDefault();

//         let data = elem.serialize();

//         $.ajax({
//             url: '/auth/profile/?type=2',
//             type: 'POST',
//             dataType: 'json',
//             data: data
//         })
//         .done(function (json) {
//             if (json.code == 'success') {
//                 $.notify("Thành công", "success");
//             } else {
//                 btn_elem.removeAttr('disabled');
//                 $.notify(json.message, "error");
//             }
//         })
//         .fail(function () {
//             $.notify('Server đang bận, xin thử lại.', "error");
//             btn_elem.removeAttr('disabled');
//         });
//     });
// });

// // Add them 03.11.2025 - ADd js addlistener


// static/sb2/js/users/profile.js
$(document).ready(function () {
  // 1) Datepicker — DÙNG DUY NHẤT DD-MM-YYYY (khớp forms.DateField input_formats=['%d-%m-%Y'])
  if ($('#birthday').length && $('#birthday').datetimepicker) {
    $('#birthday').datetimepicker({
      allowInputToggle: true,
      showClose: true,
      showClear: true,
      showTodayButton: true,
      format: 'DD-MM-YYYY',
      useCurrent: false,
      ignoreReadonly: true
    });
  }

  // 2) Luồng cập nhật hồ sơ
  const $frmUpdate  = $('#frmUpdate');
  const $btnEdit    = $('#btnEdit');     // type="button"
  const $btnConfirm = $('#btnConfirm');  // type="submit"

  // Các field cho phép thay đổi
  const $editable = $([
    '#username',
    '#email',
    '#last_name',
    '#first_name',
    '#phone',
    '#birthday input[name="birthday"]'  // input thật có name="birthday" nằm trong #birthday
  ].join(','));

  const setDisabled = (disabled) => {
    $editable.each(function () {
      $(this).prop('disabled', disabled);
    });
  };

  // Nhấn "Cập nhật" -> mở khóa, ẩn Cập nhật, hiện Xác nhận

  const unlock = ($els)=> $els.each(function(){ $(this).prop('disabled', false).removeAttr('disabled'); });
  const lock   = ($els)=> $els.each(function(){ $(this).prop('disabled', true).attr('disabled', 'disabled'); });

  $(document).on('click', '#btnEdit', e => {
  e.preventDefault();
  e.stopPropagation();
  e.stopPropagation();
  unlock($editable);
  setDisabled(false);
  $('#btnEdit').hide();
  $btnConfirm.show();
  $('#username').trigger('focus');
  });

  // Submit AJAX form cập nhật
  $frmUpdate.on('submit', function (event) {
    event.preventDefault();
    event.stopPropagation();

    const $form = $(this);
    const $thisSubmitBtn = $form.find('button[type=submit]');

    // đảm bảo enable trước khi serialize (input disabled sẽ không được gửi)
    setDisabled(false);

    // Đồng bộ giá trị ngày sinh từ widget về input
    const dp = $('#birthday').data('DateTimePicker');
    const $birthdayInput = $('#birthday').find('input[name="birthday"]');
    if (dp && dp.date() && $birthdayInput.length) {
      $birthdayInput.val(dp.date().format('DD-MM-YYYY'));
    }

    $thisSubmitBtn.prop('disabled', true);

    $.ajax({
      url: '/auth/profile/', // dùng hidden <input name="type" value="1"> trong form
      type: 'POST',
      dataType: 'json',
      data: $form.serialize()
    })
    .done(function (json) {
      if (json.code === 'success') {
        $.notify('Thành công', 'success');
        // Khóa lại form, hiện lại "Cập nhật"
        setDisabled(true);
        $btnConfirm.hide();
        $btnEdit.show();
      } else {
        $.notify(json.message || 'Có lỗi xảy ra', 'error');
        $thisSubmitBtn.prop('disabled', false);
      }
    })
    .fail(function () {
      $.notify('Server đang bận, xin thử lại.', 'error');
      $thisSubmitBtn.prop('disabled', false);
    });
  });

  // 3) Đổi mật khẩu (AJAX, scope nút theo form)
  const $frmChangePw = $('#frmChangePassword');
  $frmChangePw.on('submit', function (event) {
    event.preventDefault();
    event.stopPropagation();

    const $form = $(this);
    const $thisSubmitBtn = $form.find('button[type=submit]');
    $thisSubmitBtn.prop('disabled', true);

    $.ajax({
      url: '/auth/profile/', // dùng hidden <input name="type" value="2">
      type: 'POST',
      dataType: 'json',
      data: $form.serialize()
    })
    .done(function (json) {
      if (json.code === 'success') {
        $.notify('Thành công', 'success');
        // optional: $form[0].reset();
      } else {
        $.notify(json.message || 'Có lỗi xảy ra', 'error');
        $thisSubmitBtn.prop('disabled', false);
      }
    })
    .fail(function () {
      $.notify('Server đang bận, xin thử lại.', 'error');
      $thisSubmitBtn.prop('disabled', false);
    });
  });
});
