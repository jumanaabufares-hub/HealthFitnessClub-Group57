#importing the models package registers every model, so any script can create tables and use relationships
from models.member import Member
from models.fitness_goal import FitnessGoal
from models.health_metric import HealthMetric
from models.invoice import Invoice
from models.invoice_line_item import InvoiceLineItem
from models.payment import Payment
from models.admin_staff import AdminStaff
from models.trainer import Trainer
from models.trainer_availability import TrainerAvailability
from models.room import Room
from models.pt_session import PTSession
from models.group_class import GroupClass
from models.class_registration import ClassRegistration