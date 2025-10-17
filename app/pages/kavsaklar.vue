<!-- pages/kavsaklar.vue -->
<template>
  <div class="kavsaklar-page">
    <div class="page-header">
      <h1>Kavşak Yönetimi</h1>
      <button @click="yeniKavsakModal = true" class="btn-primary">
        + Yeni Kavşak Ekle
      </button>
    </div>

    <!-- Kavşak Listesi Tablosu -->
    <div class="table-container">
      <table class="kavsak-table">
        <thead>
          <tr>
            <th>Kavşak Kodu</th>
            <th>Ad</th>
            <th>İlçe</th>
            <th>Mahalle</th>
            <th>Durum</th>
            <th>Çalışma Modu</th>
            <th>Koordinatlar</th>
            <th>İşlemler</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="kavsak in kavsaklar" :key="kavsak.id">
            <td>{{ kavsak.kavsak_kodu }}</td>
            <td>{{ kavsak.ad }}</td>
            <td>{{ kavsak.ilce }}</td>
            <td>{{ kavsak.mahalle }}</td>
            <td>
              <span :class="['status-badge', kavsak.durum]">
                {{ kavsak.durum }}
              </span>
            </td>
            <td>{{ kavsak.calisma_modu }}</td>
            <td>{{ kavsak.enlem }}, {{ kavsak.boylam }}</td>
            <td class="actions">
              <button @click="kavsakDuzenle(kavsak)" class="btn-edit">Düzenle</button>
              <button @click="kavsakSil(kavsak.id)" class="btn-delete">Sil</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Yeni Kavşak Ekleme Modalı -->
    <div v-if="yeniKavsakModal" class="modal-overlay">
      <div class="modal">
        <div class="modal-header">
          <h2>Yeni Kavşak Ekle</h2>
          <button @click="modalKapat" class="close-btn">×</button>
        </div>

        <!-- Adım Göstergesi -->
        <div class="steps">
          <div :class="['step', { active: currentStep === 1 }]">
            <span class="step-number">1</span>
            <span class="step-text">Kavşak Bilgileri</span>
          </div>
          <div :class="['step', { active: currentStep === 2 }]">
            <span class="step-number">2</span>
            <span class="step-text">Konum Belirleme</span>
          </div>
          <div :class="['step', { active: currentStep === 3 }]">
            <span class="step-number">3</span>
            <span class="step-text">Faz Ayarları</span>
          </div>
        </div>

        <!-- Adım 1: Kavşak Bilgileri -->
        <div v-if="currentStep === 1" class="step-content">
          <div class="form-grid">
            <div class="form-group">
              <label for="kavsakKodu">Kavşak Kodu *</label>
              <input
                id="kavsakKodu"
                v-model="yeniKavsak.kavsak_kodu"
                type="text"
                placeholder="DNZ-Cinar-01"
                required
              >
            </div>
            <div class="form-group">
              <label for="kavsakAdi">Kavşak Adı *</label>
              <input
                id="kavsakAdi"
                v-model="yeniKavsak.ad"
                type="text"
                placeholder="Çınar Kavşağı"
                required
              >
            </div>
            <div class="form-group">
              <label for="ilce">İlçe *</label>
              <input
                id="ilce"
                v-model="yeniKavsak.ilce"
                type="text"
                placeholder="Merkez"
                required
              >
            </div>
            <div class="form-group">
              <label for="mahalle">Mahalle *</label>
              <input
                id="mahalle"
                v-model="yeniKavsak.mahalle"
                type="text"
                placeholder="Çınar"
                required
              >
            </div>
            <div class="form-group full-width">
              <label for="adres">Adres</label>
              <textarea
                id="adres"
                v-model="yeniKavsak.adres"
                placeholder="Kavşak adres bilgisi..."
                rows="3"
              ></textarea>
            </div>
          </div>
        </div>

        <!-- Adım 2: Konum Belirleme -->
        <div v-if="currentStep === 2" class="step-content">
          <div class="location-section">
            <div class="coordinate-inputs">
              <div class="form-group">
                <label for="enlem">Enlem</label>
                <input
                  id="enlem"
                  v-model.number="yeniKavsak.enlem"
                  type="number"
                  step="any"
                  placeholder="37.7844"
                >
              </div>
              <div class="form-group">
                <label for="boylam">Boylam</label>
                <input
                  id="boylam"
                  v-model.number="yeniKavsak.boylam"
                  type="number"
                  step="any"
                  placeholder="29.0920"
                >
              </div>
            </div>
            
            <div class="map-container">
              <p class="map-info">Haritadan tıklayarak konum seçin</p>
              <ClientOnly>
                <Harita 
                  :kavsaklar="[]"
                  :yeniKavsakKonum="yeniKavsakKonum"
                  @konum-sec="haritadanKonumSec"
                />
              </ClientOnly>
            </div>
          </div>
        </div>

        <!-- Adım 3: Faz Ayarları -->
        <div v-if="currentStep === 3" class="step-content">
          <div class="phases-section">
            <div class="phase-config">
              <h3>Faz Konfigürasyonu</h3>
              
              <div class="phase-item" v-for="(faz, index) in yeniKavsak.fazlar" :key="index">
                <div class="phase-header">
                  <h4>{{ faz.faz_adi }} ({{ faz.faz_kodu }})</h4>
                </div>
                
                <div class="phase-settings">
                  <div class="form-group">
                    <label>Minimum Yeşil Süre (sn)</label>
                    <input
                      v-model.number="faz.min_yesil"
                      type="number"
                      min="5"
                      max="30"
                      placeholder="8"
                    >
                  </div>
                  
                  <div class="form-group">
                    <label>Maksimum Yeşil Süre (sn)</label>
                    <input
                      v-model.number="faz.max_yesil"
                      type="number"
                      min="10"
                      max="60"
                      placeholder="50"
                    >
                  </div>
                  
                  <div class="form-group">
                    <label>Sarı Süre (sn)</label>
                    <input
                      v-model.number="faz.sari_sure"
                      type="number"
                      min="2"
                      max="5"
                      placeholder="3"
                    >
                  </div>
                  
                  <div class="form-group">
                    <label>Tüm Kırmızı Süre (sn)</label>
                    <input
                      v-model.number="faz.tum_kirmizi_sure"
                      type="number"
                      min="1"
                      max="5"
                      placeholder="2"
                    >
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Modal Footer -->
        <div class="modal-footer">
          <button 
            v-if="currentStep > 1" 
            @click="previousStep" 
            class="btn-secondary"
          >
            ← Geri
          </button>
          
          <button 
            v-if="currentStep < 3" 
            @click="nextStep" 
            class="btn-primary"
            :disabled="!adimGecerli"
          >
            İleri →
          </button>
          
          <button 
            v-if="currentStep === 3" 
            @click="kavsakKaydet" 
            class="btn-success"
            :disabled="kayitYukleniyor"
          >
            <span v-if="kayitYukleniyor">Kaydediliyor...</span>
            <span v-else>✅ Kavşağı Kaydet</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Kavsak, Faz } from '~/types';

// Store'lar
const kavsakStore = useKavsakStore();
const supabase = useSupabaseClient();

// State
const yeniKavsakModal = ref(false);
const currentStep = ref(1);
const kayitYukleniyor = ref(false);
const kavsaklar = ref<Kavsak[]>([]);

// Yeni kavşak form state
const yeniKavsak = ref({
  kavsak_kodu: '',
  ad: '',
  ilce: '',
  mahalle: '',
  adres: '',
  enlem: 37.7844,
  boylam: 29.0920,
  cevrim_suresi: 90,
  kayip_sure: 8,
  durum: 'aktif' as const,
  calisma_modu: 'uyarlamali' as const,
  fazlar: [
    {
      faz_kodu: 'p1',
      faz_adi: 'Kuzey-Güney',
      min_yesil: 8,
      max_yesil: 50,
      sari_sure: 3,
      tum_kirmizi_sure: 2,
      faz_tipi: 'arac',
      korumali_faz: false,
      faz_sirasi: 1
    },
    {
      faz_kodu: 'p2', 
      faz_adi: 'Doğu-Batı',
      min_yesil: 8,
      max_yesil: 50,
      sari_sure: 3,
      tum_kirmizi_sure: 2,
      faz_tipi: 'arac',
      korumali_faz: false,
      faz_sirasi: 2
    },
    {
      faz_kodu: 'p3',
      faz_adi: 'Yaya Geçidi',
      min_yesil: 5,
      max_yesil: 20,
      sari_sure: 3,
      tum_kirmizi_sure: 2,
      faz_tipi: 'yaya',
      korumali_faz: true,
      faz_sirasi: 3
    }
  ] as Faz[]
});

// Harita konumu için computed
const yeniKavsakKonum = computed(() => ({
  enlem: yeniKavsak.value.enlem,
  boylam: yeniKavsak.value.boylam
}));

// Adım geçerlilik kontrolü
const adimGecerli = computed(() => {
  switch (currentStep.value) {
    case 1:
      return yeniKavsak.value.kavsak_kodu && 
             yeniKavsak.value.ad && 
             yeniKavsak.value.ilce && 
             yeniKavsak.value.mahalle;
    case 2:
      return yeniKavsak.value.enlem && yeniKavsak.value.boylam;
    case 3:
      return yeniKavsak.value.fazlar.every(faz => 
        faz.min_yesil && faz.max_yesil && faz.sari_sure
      );
    default:
      return false;
  }
});

// Fonksiyonlar
const haritadanKonumSec = (konum: { lat: number; lng: number }) => {
  yeniKavsak.value.enlem = konum.lat;
  yeniKavsak.value.boylam = konum.lng;
};

const nextStep = () => {
  if (currentStep.value < 3) {
    currentStep.value++;
  }
};

const previousStep = () => {
  if (currentStep.value > 1) {
    currentStep.value--;
  }
};

const modalKapat = () => {
  yeniKavsakModal.value = false;
  currentStep.value = 1;
  // Formu sıfırla
  Object.assign(yeniKavsak.value, {
    kavsak_kodu: '',
    ad: '',
    ilce: '',
    mahalle: '',
    adres: '',
    enlem: 37.7844,
    boylam: 29.0920,
    fazlar: [...yeniKavsak.value.fazlar.map(faz => ({ ...faz }))]
  });
};

const kavsakKaydet = async () => {
  kayitYukleniyor.value = true;
  
  try {
    // 1. Kavşağı veritabanına kaydet
    const { data: kavsakData, error: kavsakError } = await supabase
      .from('kavsaklar')
      .insert([{
        kavsak_kodu: yeniKavsak.value.kavsak_kodu,
        ad: yeniKavsak.value.ad,
        enlem: yeniKavsak.value.enlem,
        boylam: yeniKavsak.value.boylam,
        adres: yeniKavsak.value.adres,
        ilce: yeniKavsak.value.ilce,
        mahalle: yeniKavsak.value.mahalle,
        cevrim_suresi: yeniKavsak.value.cevrim_suresi,
        kayip_sure: yeniKavsak.value.kayip_sure,
        durum: yeniKavsak.value.durum,
        calisma_modu: yeniKavsak.value.calisma_modu,
        kontrolcu_ip: '127.0.0.1',
        kontrolcu_port: 5000
      }])
      .select()
      .single();

    if (kavsakError) throw kavsakError;

    // 2. Fazları kaydet
    const fazlarToInsert = yeniKavsak.value.fazlar.map(faz => ({
      kavsak_id: kavsakData.id,
      ...faz
    }));

    const { error: fazError } = await supabase
      .from('kavsak_fazlari')
      .insert(fazlarToInsert);

    if (fazError) throw fazError;

    // 3. Başarı mesajı ve modal kapatma
    alert('Kavşak başarıyla kaydedildi!');
    modalKapat();
    
    // 4. Listeyi yenile
    kavsaklariYukle();

  } catch (error: any) {
    console.error('Kavşak kaydetme hatası:', error);
    alert(`Kavşak kaydedilemedi: ${error.message}`);
  } finally {
    kayitYukleniyor.value = false;
  }
};

const kavsaklariYukle = async () => {
  try {
    const { data, error } = await supabase
      .from('kavsaklar')
      .select('*')
      .order('olusturulma_tarihi', { ascending: false });

    if (error) throw error;
    kavsaklar.value = data || [];
  } catch (error) {
    console.error('Kavşaklar yüklenirken hata:', error);
  }
};

const kavsakDuzenle = (kavsak: Kavsak) => {
  // Düzenleme işlemi - şimdilik basit alert
  alert(`"${kavsak.ad}" kavşağını düzenleme özelliği yakında eklenecek!`);
};

const kavsakSil = async (id: string) => {
  if (confirm('Bu kavşağı silmek istediğinizden emin misiniz?')) {
    try {
      const { error } = await supabase
        .from('kavsaklar')
        .delete()
        .eq('id', id);

      if (error) throw error;
      
      alert('Kavşak başarıyla silindi!');
      kavsaklariYukle();
    } catch (error: any) {
      console.error('Kavşak silme hatası:', error);
      alert(`Kavşak silinemedi: ${error.message}`);
    }
  }
};

// Sayfa yüklendiğinde kavşakları getir
onMounted(() => {
  kavsaklariYukle();
});
</script>

<style scoped>
.kavsaklar-page {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 2px solid #e0e0e0;
}

.page-header h1 {
  color: #2c3e50;
  margin: 0;
}

/* Tablo Stilleri */
.table-container {
  background: white;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  overflow: hidden;
}

.kavsak-table {
  width: 100%;
  border-collapse: collapse;
}

.kavsak-table th {
  background: #f8f9fa;
  padding: 15px;
  text-align: left;
  font-weight: 600;
  color: #2c3e50;
  border-bottom: 2px solid #e9ecef;
}

.kavsak-table td {
  padding: 12px 15px;
  border-bottom: 1px solid #e9ecef;
}

.status-badge {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 0.8em;
  font-weight: 500;
}

.status-badge.aktif {
  background: #d4edda;
  color: #155724;
}

.status-badge.pasif {
  background: #f8d7da;
  color: #721c24;
}

.status-badge.bakim {
  background: #fff3cd;
  color: #856404;
}

.actions {
  display: flex;
  gap: 8px;
}

/* Modal Stilleri */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal {
  background: white;
  border-radius: 12px;
  width: 100%;
  max-width: 800px;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 30px;
  border-bottom: 1px solid #e0e0e0;
  background: #f8f9fa;
}

.modal-header h2 {
  margin: 0;
  color: #2c3e50;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #6c757d;
}

.close-btn:hover {
  color: #495057;
}

/* Adım Göstergesi */
.steps {
  display: flex;
  padding: 20px 30px;
  background: #f8f9fa;
  border-bottom: 1px solid #e0e0e0;
}

.step {
  display: flex;
  align-items: center;
  flex: 1;
  color: #6c757d;
}

.step.active {
  color: #007bff;
  font-weight: 600;
}

.step-number {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #6c757d;
  color: white;
  margin-right: 10px;
  font-size: 14px;
}

.step.active .step-number {
  background: #007bff;
}

.step:not(:last-child) {
  position: relative;
}

.step:not(:last-child)::after {
  content: '';
  position: absolute;
  right: -10px;
  top: 50%;
  transform: translateY(-50%);
  width: 20px;
  height: 2px;
  background: #e0e0e0;
}

/* Step İçerikleri */
.step-content {
  padding: 30px;
  flex: 1;
  overflow-y: auto;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group.full-width {
  grid-column: 1 / -1;
}

.form-group label {
  margin-bottom: 5px;
  font-weight: 500;
  color: #495057;
}

.form-group input,
.form-group textarea {
  padding: 10px;
  border: 1px solid #ced4da;
  border-radius: 6px;
  font-size: 14px;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 0 2px rgba(0,123,255,0.25);
}

/* Konum Bölümü */
.location-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.coordinate-inputs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.map-container {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  overflow: hidden;
}

.map-info {
  padding: 10px 15px;
  background: #f8f9fa;
  margin: 0;
  font-size: 14px;
  color: #6c757d;
}

/* Faz Ayarları */
.phases-section {
  max-height: 400px;
  overflow-y: auto;
}

.phase-item {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  margin-bottom: 20px;
  overflow: hidden;
}

.phase-header {
  background: #f8f9fa;
  padding: 15px 20px;
  border-bottom: 1px solid #e0e0e0;
}

.phase-header h4 {
  margin: 0;
  color: #495057;
}

.phase-settings {
  padding: 20px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
}

/* Modal Footer */
.modal-footer {
  padding: 20px 30px;
  border-top: 1px solid #e0e0e0;
  background: #f8f9fa;
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

/* Buton Stilleri */
.btn-primary, .btn-secondary, .btn-success, .btn-edit, .btn-delete {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s;
}

.btn-primary {
  background: #007bff;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: #0056b3;
}

.btn-primary:disabled {
  background: #6c757d;
  cursor: not-allowed;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background: #545b62;
}

.btn-success {
  background: #28a745;
  color: white;
}

.btn-success:hover:not(:disabled) {
  background: #1e7e34;
}

.btn-edit {
  background: #ffc107;
  color: black;
  padding: 6px 12px;
  font-size: 12px;
}

.btn-delete {
  background: #dc3545;
  color: white;
  padding: 6px 12px;
  font-size: 12px;
}

.btn-edit:hover {
  background: #e0a800;
}

.btn-delete:hover {
  background: #c82333;
}

/* Responsive */
@media (max-width: 768px) {
  .form-grid,
  .coordinate-inputs {
    grid-template-columns: 1fr;
  }
  
  .page-header {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .steps {
    flex-direction: column;
    gap: 15px;
  }
  
  .step:not(:last-child)::after {
    display: none;
  }
}
</style>