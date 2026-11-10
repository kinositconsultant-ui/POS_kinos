from django.db import models

# 1. MODEL KATEGORI
class Kategoria(models.Model):
    naran = models.CharField(max_length=100, verbose_name="Naran Kategoria")
    deskrisaun = models.TextField(blank=True, null=True, verbose_name="deskrisaun")
    persen_margin = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=20.00, 
        help_text="Margin lukru porsento (%) ba kada kategoria"
    )

    def __str__(self):
        return self.naran
    
    class Meta:
        verbose_name_plural = "Kategoria"


# 2. MODEL MARKA (MEREK)
class Marka(models.Model):
    naran = models.CharField(max_length=100, verbose_name="Naran Merek/Brand")
    deskrisaun = models.TextField(blank=True, null=True, verbose_name="Deskrisaun")

    def __str__(self):
        return self.naran
    
    class Meta:
        verbose_name_plural = "Marka"

# 3. MODEL UTAMA: PRODUTU
class Produtu(models.Model):
    naran = models.CharField(max_length=200, verbose_name="Naran Produtu")
    kategoria = models.ForeignKey(Kategoria, on_delete=models.SET_NULL, null=True, blank=True, related_name='produtu')
    marka = models.ForeignKey(Marka, on_delete=models.SET_NULL, null=True, blank=True, related_name='produtu') 
    barcode = models.CharField(max_length=50, unique=True, blank=True, null=True)
    
    # Harga & Stok (Sesuai kolom asli database Anda)
    folin_sosa = models.DecimalField(max_digits=50, decimal_places=2, verbose_name="Pressu Sosa")
    folin_faan = models.DecimalField(max_digits=50, decimal_places=2, verbose_name="Pressu Fa'an")
    stok_agora = models.IntegerField(default=0, verbose_name="Stock Agora")
    stok_minimum = models.IntegerField(default=20, verbose_name="Stock Minimum")
    foto = models.ImageField(upload_to='produk_foto/', null=True, blank=True)
    
    # Status & Audit
    is_active = models.BooleanField(default=True)
    data_kriasaun = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.naran

    @property
    def butuh_restock(self):
        return self.stok_agora <= 20
    
    class Meta:
        verbose_name_plural = "Produtu"