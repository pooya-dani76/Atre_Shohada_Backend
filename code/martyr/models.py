from django.db import models
from django_jalali.db import models as jmodels
from utils.abstracts import WebPImageModel
from utils.abstracts import Publishable, TimeStamped



class MarriageStatus(models.TextChoices):
        SINGLE = 'single', 'مجرد'
        MARRIED = 'married', 'متأهل'
    
class GraduationLevel(models.TextChoices):
    BELOW_DIPLOMA = 'below_diploma', 'زیر دیپلم'
    DIPLOMA = 'diploma', 'دیپلم'
    ASSOCIATE = 'associate', 'فوق دیپلم'
    BACHELOR = 'bachelor', 'لیسانس'
    MASTER = 'master', 'فوق لیسانس'
    PHD = 'phd', 'دکترا'  
    POST_DOCTORAL = 'post_doctoral', 'فوق دکترا'
    HOZAVI = 'hozavi', 'حوزوی'
    
class MartyrDispatchType(TimeStamped, Publishable):
    '''Model representing the dispatch type of a Martyr.'''
    
    name = models.CharField(verbose_name='نوع اعزام', max_length=50, unique=True)
    description = models.TextField(verbose_name='توضیحات نوع اعزام', null=True, blank=True)

    def __str__(self):
        '''Return the name of the MartyrDispatchType for display purposes.'''
        return self.name

    class Meta:
        verbose_name = 'نوع اعزام شهید'
        verbose_name_plural = 'انواع اعزام شهید'
        db_table = "MartyrDispatchType"
        ordering = ['-created_at']    
    
    
    
class MartyrCategory(TimeStamped, Publishable):
    '''Model representing the category of a Martyr.'''
    
    name = models.CharField(verbose_name='نام دسته بندی', max_length=50, unique=True)
    description = models.TextField(verbose_name='توضیحات دسته بندی', null=True, blank=True)

    def __str__(self):
        '''Return the name of the MartyrCategory for display purposes.'''
        return self.name

    class Meta:
        verbose_name = 'دسته بندی شهید'
        verbose_name_plural = 'دسته بندی های شهید'
        db_table = "MartyrCategory"
        ordering = ['-created_at']



class Martyr(WebPImageModel, Publishable, TimeStamped):
    '''Model representing a Martyr with their information, testament, biography, and narrative.'''
    
    # Martyr's personal information
    first_name = models.CharField(verbose_name="نام شهید", max_length=255)
    last_name = models.CharField(verbose_name="نام خانوادگی شهید", max_length=255)
    birth_year = models.PositiveSmallIntegerField(verbose_name='سال تولد', null=True, blank=True)
    father_name = models.CharField(verbose_name="نام پدر شهید", max_length=255, null=True, blank=True)
    graduation = models.CharField(verbose_name="تحصیلات شهید", choices=GraduationLevel.choices, max_length=20, null=True, blank=True)
    marriage_status = models.CharField(verbose_name="وضعیت تاهل شهید", choices=MarriageStatus.choices, max_length=20, null=True, blank=True)
    children_count = models.PositiveIntegerField(verbose_name="تعداد فرزندان شهید", null=True, blank=True)
    cover_image = models.ImageField(verbose_name="تصویر کاوری شهید", upload_to='martyr_cover_images/', null=True, blank=True)
    identity_image = models.ImageField(verbose_name="تصویر شناسنامه شهید", upload_to='martyr_identity_images/', null=True, blank=True)
    category = models.ForeignKey(MartyrCategory, verbose_name='دسته بندی', on_delete=models.SET_NULL, null=True, blank=True)

    # Martyr's dispatch information
    dispatch_type = models.ForeignKey(MartyrDispatchType, verbose_name='نوع اعزام', on_delete=models.SET_NULL, null=True, blank=True)
    dispatch_location = models.CharField(verbose_name='محل اعزام', max_length=150, null=True, blank=True)
    dispatch_year = models.PositiveSmallIntegerField(verbose_name='تاریخ اعزام', null=True, blank=True)
    dispatching_unit = models.CharField(verbose_name='یگان اعزام کننده', max_length=100, null=True, blank=True)
    operation_name = models.CharField(verbose_name='نام عملیات', max_length=150, null=True, blank=True)
    responsibility = models.CharField(verbose_name='مسئولیت', max_length=100, null=True, blank=True)
    
    # Martyr's martyrdom information
    martyrdom_location = models.CharField(verbose_name='محل شهادت', max_length=150, null=True, blank=True)
    martyrdom_date = jmodels.jDateField(verbose_name="تاریخ شهادت", auto_now=False, auto_now_add=False, null=True, blank=True)
    
    # Martyr's grave information
    grave_location = models.CharField(verbose_name='مشخصات مزار', max_length=200, null=True, blank=True)
    plot_number = models.PositiveIntegerField(verbose_name='قطعه', null=True, blank=True)
    row_number = models.PositiveSmallIntegerField(verbose_name='ردیف', null=True, blank=True)
    grave_number = models.PositiveSmallIntegerField(verbose_name='شماره', null=True, blank=True)

    testament = models.TextField(verbose_name="وصیت نامه", null=True, blank=True)
    biography = models.TextField(verbose_name="زندگینامه", null=True, blank=True)
    narrative = models.TextField(verbose_name="روایت نامه", null=True, blank=True)
    
    salavat_count = models.PositiveIntegerField(verbose_name="تعداد صلوات", default=0)
    special_martyr = models.BooleanField(verbose_name="شهید ویژه", default=False)

    def __str__(self):
        '''Return the name of the Martyr for display purposes.'''
        return f"{self.first_name} {self.last_name}"  
    
    class Meta:
        verbose_name = 'شهید'
        verbose_name_plural = 'شهدا'
        db_table = "Martyr"
        ordering = ['-created_at']       
        unique_together = ('first_name', 'last_name')
