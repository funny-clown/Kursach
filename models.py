from django.db import models
from django.contrib.auth.models import AbstractUser


class Role(models.Model):
    """Роли пользователей: Пациент, Врач, Администратор"""
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    """Расширенная модель пользователя"""
    patronymic = models.CharField(max_length=100, blank=True, null=True)
    birth_date = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    passport_data = models.CharField(max_length=50, blank=True, null=True)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name='users', null=True)

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Specialization(models.Model):
    """Специализации врачей"""
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Doctor(models.Model):
    """Дополнительная информация о врачах"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name='doctor_info')
    specialization = models.ForeignKey(Specialization, on_delete=models.PROTECT)
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Доктор {self.user.last_name} {self.user.first_name}"


class Symptom(models.Model):
    """Справочник симптомов"""
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class Disease(models.Model):
    """Справочник заболеваний"""
    name = models.CharField(max_length=255)
    description = models.TextField()

    def __str__(self):
        return self.name


class DiseaseSymptom(models.Model):
    """Связь заболеваний и симптомов"""
    SEVERITY_CHOICES = [
        (1, 'Низкий'),
        (2, 'Ниже среднего'),
        (3, 'Средний'),
        (4, 'Выше среднего'),
        (5, 'Высокий'),
    ]

    disease = models.ForeignKey(Disease, on_delete=models.CASCADE, related_name='symptoms')
    symptom = models.ForeignKey(Symptom, on_delete=models.CASCADE)
    severity_level = models.IntegerField(choices=SEVERITY_CHOICES, default=3)

    class Meta:
        unique_together = ['disease', 'symptom']

    def __str__(self):
        return f"{self.disease.name} - {self.symptom.name}"


class Appointment(models.Model):
    """Запись на приём"""
    STATUS_CHOICES = [
        ('scheduled', 'Запланирован'),
        ('completed', 'Завершён'),
        ('cancelled', 'Отменён'),
    ]

    patient = models.ForeignKey(User, on_delete=models.PROTECT, related_name='appointments_as_patient')
    doctor = models.ForeignKey(User, on_delete=models.PROTECT, related_name='appointments_as_doctor')
    appointment_datetime = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    complaints = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Приём {self.patient.last_name} к {self.doctor.last_name}"


class MedicalRecord(models.Model):
    """История болезни"""
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, primary_key=True,
                                       related_name='medical_record')
    symptoms_list = models.JSONField(null=True, blank=True)
    suggested_diagnosis = models.ForeignKey(Disease, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    final_diagnosis = models.ForeignKey(Disease, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    treatment = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Медицинская запись для приёма {self.appointment.id}"


class Prescription(models.Model):
    """Назначения"""
    medical_record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, related_name='prescriptions')
    medication_name = models.CharField(max_length=255)
    dosage = models.CharField(max_length=100, blank=True, null=True)
    duration = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.medication_name}"


class SearchHistory(models.Model):
    """История поиска"""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='search_history')
    symptoms_searched = models.JSONField()
    results_count = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Поиск от {self.created_at.strftime('%d.%m.%Y')}"