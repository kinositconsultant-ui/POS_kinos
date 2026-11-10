// Call the dataTables jQuery plugin
// $(document).ready(function() {
//   $('#dataTable').DataTable();
// });

$(document).ready(function() {
    $('#tabelProdutu').DataTable({
        "pageLength": 100, // Pilihan default saat halaman dibuka
        "lengthMenu": [[10, 25, 50, 100, -1], [10, 25, 50, 100, "Semua"]]
    });
});