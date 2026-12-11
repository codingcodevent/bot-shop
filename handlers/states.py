from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    """Ro'yxatdan o'tish FSM holatlari."""
    waiting_first_name = State()
    waiting_last_name = State()
    waiting_contact = State()


class LocationStates(StatesGroup):
    """Manzil kiritish FSM holatlari."""
    waiting_address_text = State()
    waiting_location = State()


class ProfileEditStates(StatesGroup):
    """Profilni tahrirlash FSM holatlari."""
    editing_first_name = State()
    editing_last_name = State()
    editing_address_text = State()
    editing_location = State()


class AdminCategoryStates(StatesGroup):
    """Admin kategoriya yaratish holatlari."""
    name_ru = State()
    name_en = State()
    confirm = State()


class AdminProductStates(StatesGroup):
    """Admin mahsulot qo'shish holatlari."""
    category = State()
    name_ru = State()
    name_en = State()
    description_ru = State()
    description_en = State()
    price_stars = State()
    photo = State()
    confirm = State()


# Moslik uchun eski sinf nomlari (backward compatibility)
Registration = RegistrationStates
Location = LocationStates
AddProduct = AdminProductStates
AddCategory = AdminCategoryStates

