from django.db import models


class PoliceStation(models.Model):
    station_state = models.CharField(max_length=100)
    station_city = models.CharField(max_length=100)
    station_name = models.CharField(max_length=200)
    station_locality = models.CharField(max_length=200)
    station_areacode = models.CharField(max_length=10)
    station_contact = models.CharField(max_length=15)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.station_name} — {self.station_city}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Police Station'
        verbose_name_plural = 'Police Stations'


class PoliceOfficer(models.Model):
    officer_station = models.ForeignKey(
        PoliceStation, on_delete=models.CASCADE, related_name='officers'
    )
    officer_badgeno = models.CharField(max_length=50, unique=True)
    officer_name = models.CharField(max_length=200)
    officer_email = models.EmailField(unique=True)
    officer_contact = models.CharField(max_length=15)
    officer_profile_pic = models.ImageField(
        upload_to='officer_photos/', blank=True, null=True
    )
    officer_password = models.CharField(max_length=255)
    officer_otp = models.CharField(max_length=6, blank=True, null=True)
    otp_created_at = models.DateTimeField(blank=True, null=True)
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.officer_name} ({self.officer_badgeno})"

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Police Officer'
        verbose_name_plural = 'Police Officers'


class Criminal(models.Model):
    CRIME_CHOICES = [
        ('Murder', 'Murder'),
        ('Robbery', 'Robbery'),
        ('Theft', 'Theft'),
        ('Assault', 'Assault'),
        ('Fraud', 'Fraud'),
        ('Kidnapping', 'Kidnapping'),
        ('Drug Trafficking', 'Drug Trafficking'),
        ('Cyber Crime', 'Cyber Crime'),
        ('Terrorism', 'Terrorism'),
        ('Other', 'Other'),
    ]

    criminal_aadhar = models.CharField(max_length=12, unique=True)
    criminal_name = models.CharField(max_length=200)
    criminal_email = models.EmailField(blank=True, null=True)
    criminal_contact = models.CharField(max_length=15, blank=True)
    criminal_city = models.CharField(max_length=100)
    criminal_state = models.CharField(max_length=100, blank=True)
    criminal_profile = models.ImageField(upload_to='criminal_photos/')
    crime_type = models.CharField(max_length=100, choices=CRIME_CHOICES)
    crime_description = models.TextField()
    crime_date = models.DateField()

    # Blockchain hash fields (SHA-256 of each sensitive field)
    aadhar_blk = models.CharField(max_length=255, blank=True)
    type_blk = models.CharField(max_length=255, blank=True)
    desc_blk = models.CharField(max_length=255, blank=True)
    date_blk = models.CharField(max_length=255, blank=True)
    blockchain_tx = models.CharField(max_length=255, blank=True)  # Ganache tx hash
    blockchain_status = models.CharField(
        max_length=20,
        choices=[('pending', 'Pending'), ('stored', 'Stored'), ('simulated', 'Simulated')],
        default='pending'
    )

    added_by = models.ForeignKey(
        'PoliceOfficer', on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.criminal_name} — {self.crime_type}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Criminal'
        verbose_name_plural = 'Criminals'


class SearchLog(models.Model):
    officer = models.ForeignKey(
        PoliceOfficer, on_delete=models.SET_NULL, null=True, related_name='searches'
    )
    search_image = models.ImageField(upload_to='search_logs/')
    result_count = models.IntegerField(default=0)
    match_found = models.BooleanField(default=False)
    searched_at = models.DateTimeField(auto_now_add=True)
    blockchain_tx = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Search by {self.officer} at {self.searched_at}"

    class Meta:
        ordering = ['-searched_at']
        verbose_name = 'Search Log'
        verbose_name_plural = 'Search Logs'
