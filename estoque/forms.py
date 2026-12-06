"""
Formulários. Um ModelForm cria os campos a partir do model e já valida
(tipo, tamanho, obrigatório) no servidor.
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Location, Product, StockItem

# Campo de data como texto simples: o usuário digita dd/mm/aaaa
# (com LANGUAGE_CODE = 'pt-br' o Django já entende esse formato)
CAMPO_DATA = forms.TextInput(attrs={'placeholder': 'dd/mm/aaaa'})


class CadastroForm(UserCreationForm):
    """Cadastro de usuário (nome de usuário, e-mail e senha com confirmação)."""
    email = forms.EmailField(label='E-mail')

    class Meta:
        model = User
        fields = ['username', 'email']


class LocalForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ['name']


class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['barcode', 'name', 'brand', 'category', 'nutriscore',
                  'kcal_100g', 'protein_100g', 'carbs_100g', 'fat_100g']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # o Django põe "---------" como opção vazia; trocamos por texto em português
        self.fields['category'].empty_label = 'Selecione...'
        self.fields['nutriscore'].choices = [('', 'Selecione...')] + [(letra, letra) for letra in 'ABCDE']


class ItemForm(forms.ModelForm):
    class Meta:
        model = StockItem
        fields = ['product', 'location', 'quantity', 'unit',
                  'expiry_date', 'purchase_date', 'unit_price', 'notes']
        widgets = {'expiry_date': CAMPO_DATA, 'purchase_date': CAMPO_DATA,
                   'notes': forms.Textarea(attrs={'rows': 2})}

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        # o usuário só pode escolher locais que são dele
        self.fields['location'].queryset = Location.objects.filter(owner=usuario)
        self.fields['location'].empty_label = 'Selecione...'
        self.fields['product'].empty_label = 'Selecione...'


class MovimentoForm(forms.Form):
    kind = forms.ChoiceField(label='Tipo', choices=[('consumo', 'Consumo'), ('descarte', 'Descarte')])
    quantity = forms.DecimalField(label='Quantidade', min_value=0.001, max_digits=10,
                                  decimal_places=3)
    reason = forms.ChoiceField(label='Motivo (só para descarte)', required=False,
                               choices=[('', 'Selecione...'), ('vencido', 'Vencido'),
                                        ('estragado', 'Estragado'), ('outro', 'Outro')])

    def clean(self):
        dados = super().clean()
        if dados.get('kind') == 'descarte' and not dados.get('reason'):
            self.add_error('reason', 'Informe o motivo do descarte.')
        return dados
