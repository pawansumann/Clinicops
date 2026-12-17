from django.db import models

class Doctor(models.Model):
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    fee = models.IntegerField(default=500)
    available_time = models.CharField(max_length=100, default="10:00 AM - 5:00 PM")

    def __str__(self):
        return f"Dr. {self.name} ({self.specialization})"


class Patient(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    phone = models.CharField(max_length=15)
    last_visit = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, default='Pending')  # Pending, Completed, Cancelled

    def __str__(self):
        return self.name


class Appointment(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True, blank=True)
    department = models.CharField(max_length=100, default='General')
    appointment_date = models.DateField()
    time_slot = models.CharField(max_length=50, default='')
    token_number = models.IntegerField(default=101)
    problem = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Token #{self.token_number} - {self.patient}"

    
class Payment(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    amount = models.IntegerField()
    payment_method = models.CharField(max_length=50, default='UPI')
    status = models.CharField(max_length=20, default='Paid')
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient} - ₹{self.amount}"


class RoomAllotment(models.Model):
    room_number = models.CharField(max_length=20)
    room_type = models.CharField(max_length=50)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True, blank=True)
    allotment_date = models.DateField()
    discharge_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=30, default='Allotted')

    def __str__(self):
        return f"Room {self.room_number} - {self.room_type}"


class RoomAllotment(models.Model):
    room_number = models.CharField(max_length=20)
    room_type = models.CharField(max_length=50)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True, blank=True)
    allotment_date = models.DateField()
    discharge_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=30, default='Allotted')

    def __str__(self):
        return f"Room {self.room_number} - {self.room_type}"