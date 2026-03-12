from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import os
from datetime import date


class Avaliado(models.Model):
    """Modelo para representar uma pessoa avaliada"""
    nome = models.CharField(max_length=200, verbose_name="Nome Completo")
    email = models.EmailField(blank=True, null=True, verbose_name="E-mail")
    telefone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Telefone")
    data_nascimento = models.DateField(blank=True, null=True, verbose_name="Data de Nascimento")
    altura = models.FloatField(
        validators=[MinValueValidator(0.5), MaxValueValidator(2.5)],
        verbose_name="Altura (m)",
        help_text="Altura em metros (ex: 1.75)"
    )
    sexo = models.CharField(
        max_length=1,
        choices=[('M', 'Masculino'), ('F', 'Feminino')],
        verbose_name="Sexo"
    )
    observacoes = models.TextField(blank=True, null=True, verbose_name="Observações")
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        verbose_name = "Avaliado"
        verbose_name_plural = "Avaliados"
        ordering = ['nome']

    def __str__(self):
        return self.nome

    @property
    def idade(self):
        """Calcula a idade baseada na data de nascimento"""
        if self.data_nascimento:
            hoje = timezone.now().date()
            return hoje.year - self.data_nascimento.year - (
                (hoje.month, hoje.day) < (self.data_nascimento.month, self.data_nascimento.day)
            )
        return None

    def get_ultima_avaliacao(self):
        """Retorna a última avaliação do avaliado"""
        return self.avaliacoes.order_by('-data_avaliacao').first()

    def get_total_avaliacoes(self):
        """Retorna o total de avaliações do avaliado"""
        return self.avaliacoes.count()


def upload_pdf_path(instance, filename):
    """Define o caminho para upload de PDFs"""
    return f'avaliacoes/{instance.avaliado.id}/{filename}'



class Avaliacao(models.Model):
    avaliado = models.ForeignKey(
        'Avaliado',
        on_delete=models.CASCADE,
        related_name='avaliacoes',
        verbose_name="Avaliado"
    )
    numero_avaliacao = models.PositiveIntegerField(verbose_name="Número da Avaliação")
    data_avaliacao = models.DateField(verbose_name="Data da Avaliação")

    peso_atual = models.FloatField(validators=[MinValueValidator(20), MaxValueValidator(300)], verbose_name="Peso Atual (kg)", blank=True, null=True)
    altura = models.FloatField(validators=[MinValueValidator(1.0), MaxValueValidator(2.5)], verbose_name="Altura (m)")

    # Dobras cutâneas individuais (mm)
    subscapular = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(50)], verbose_name="Subscapular (mm)")
    tricipital = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(50)], verbose_name="Tricipital (mm)")
    bicipital = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(50)], verbose_name="Bicipital (mm)")
    peitoral = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(50)], verbose_name="Peitoral (mm)")
    axilar_media = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(50)], verbose_name="Axilar Média (mm)")
    supra_iliaca = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(50)], verbose_name="Supra-ilíaca (mm)")
    abdominal = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(90)], verbose_name="Abdominal (mm)")
    coxa = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], verbose_name="Coxa (mm)")
    panturrilha = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(50)], verbose_name="Panturrilha (mm)")

    # Perimetria (cm)
    ombro = models.FloatField(blank=True, null=True, verbose_name="Ombro (cm)")
    torax = models.FloatField(blank=True, null=True, verbose_name="Tórax (cm)")
    cintura = models.FloatField(blank=True, null=True, verbose_name="Cintura (cm)")
    abdomen = models.FloatField(blank=True, null=True, verbose_name="Abdômen (cm)")
    quadril = models.FloatField(blank=True, null=True, verbose_name="Quadril (cm)")
    braco_direito = models.FloatField(blank=True, null=True, verbose_name="Braço Direito (cm)")
    braco_esquerdo = models.FloatField(blank=True, null=True, verbose_name="Braço Esquerdo (cm)")
    antebraco_direito = models.FloatField(blank=True, null=True, verbose_name="Antebraço Direito (cm)")
    antebraco_esquerdo = models.FloatField(blank=True, null=True, verbose_name="Antebraço Esquerdo (cm)")
    coxa_direita = models.FloatField(blank=True, null=True, verbose_name="Coxa Direita (cm)")
    coxa_esquerda = models.FloatField(blank=True, null=True, verbose_name="Coxa Esquerda (cm)")
    panturrilha_direita = models.FloatField(blank=True, null=True, verbose_name="Panturrilha Direita (cm)")
    panturrilha_esquerda = models.FloatField(blank=True, null=True, verbose_name="Panturrilha Esquerda (cm)")

    # Composição corporal calculada
    soma_dobras = models.FloatField(default=0, verbose_name="Soma 7 Dobras (mm)")
    todas_dobras = models.FloatField(default=0, verbose_name="Soma todas Dobras (mm)")
    imc = models.FloatField(default=0, verbose_name="IMC", blank=True, null=True)
    rcq = models.FloatField(default=0, verbose_name="RCQ", blank=True, null=True)
    percentual_gordura = models.FloatField(default=0, verbose_name="% Gordura Corporal", blank=True, null=True)
    massa_gorda = models.FloatField(default=0, verbose_name="Massa Gorda (kg)")
    massa_livre_gordura = models.FloatField(default=0, verbose_name="Massa Livre de Gordura (kg)")
    massa_muscular = models.FloatField(default=0, verbose_name="Massa Muscular Estimada (kg)")
    massa_residual = models.FloatField(default=0, verbose_name="Massa Residual (kg)")
    massa_ossea = models.FloatField(default=0, verbose_name="Massa Óssea (kg)")

    arquivo_pdf = models.FileField(upload_to='avaliacoes/pdf/', blank=True, null=True, verbose_name="Arquivo PDF")
    observacoes = models.TextField(blank=True, null=True, verbose_name="Observações")

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)


    # método save() completo corrigido utilizando soma correta de dobras Jackson & Pollock,
    # densidade via fórmula Siri e percentual de gordura coerente com peso atual.
    def save(self, *args, **kwargs):
        # Incrementa o número da avaliação automaticamente
        if not self.numero_avaliacao:
            ultima = Avaliacao.objects.filter(avaliado=self.avaliado).order_by('-numero_avaliacao').first()
            self.numero_avaliacao = ultima.numero_avaliacao + 1 if ultima else 1

        # Soma das 7 dobras cutâneas do protocolo Jackson & Pollock
        self.soma_dobras = (
            self.subscapular +
            self.tricipital +
            self.peitoral +
            self.axilar_media +
            self.supra_iliaca +
            self.abdominal +
            self.coxa
        )

        self.todas_dobras = (
            self.subscapular +
            self.tricipital +
            self.bicipital +
            self.peitoral +
            self.axilar_media +
            self.supra_iliaca +
            self.abdominal +
            self.coxa +
            self.panturrilha
        )

        # Cálculo do IMC
        self.imc = round(self.peso_atual / (self.altura ** 2), 2)

        # Cálculo do RCQ (Relação Cintura Quadril), se valores válidos
        if self.cintura and self.quadril and self.quadril > 0:
            self.rcq = round(self.cintura / self.quadril, 2)

        # Coleta de idade e sexo do avaliado
        idade = self.avaliado.idade if self.avaliado and self.avaliado.idade is not None else 30
        sexo = self.avaliado.sexo.upper() if self.avaliado and self.avaliado.sexo else 'M'

        # Cálculo da densidade corporal pelo protocolo Jackson & Pollock
        if sexo == 'M':
            densidade = (
                1.112
                - (0.00043499 * self.soma_dobras)
                + (0.00000055 * (self.soma_dobras ** 2))
                - (0.00028826 * idade)
            )

        elif sexo == 'F':
            densidade = (
                1.097
                - (0.00046971 * self.soma_dobras)
                + (0.00000056 * (self.soma_dobras ** 2))
                - (0.00012828 * idade)
            )
        else:
            # fallback para 'M' se sexo inválido
            densidade = (
                1.112
                - (0.00043499 * self.soma_dobras)
                + (0.00000055 * (self.soma_dobras ** 2))
                - (0.00028826 * idade)
            )

        # Cálculo do percentual de gordura pela fórmula de Siri
        self.percentual_gordura = round((495 / densidade) - 450, 2)

        # Massa gorda em kg
        self.massa_gorda = round(self.peso_atual * (self.percentual_gordura / 100), 1)

        # Massa livre de gordura
        self.massa_livre_gordura = round(self.peso_atual - self.massa_gorda, 1)

        # Massa residual padrão 24%
        self.massa_residual = round(self.peso_atual * 0.24, 1)

        # Massa óssea padrão 15%
        self.massa_ossea = round(self.peso_atual * 0.15, 1)

        # Massa muscular calculada
        self.massa_muscular = round(
            self.massa_livre_gordura - self.massa_residual - self.massa_ossea, 1
        )

        # Salvar objeto
        super().save(*args, **kwargs)


    @property
    def classificacao_imc(self):
        if self.imc < 18.5:
            return "Abaixo do peso"
        elif self.imc < 25:
            return "Peso normal"
        elif self.imc < 30:
            return "Sobrepeso"
        elif self.imc < 35:
            return "Obesidade Grau 1"
        elif self.imc < 40:
            return "Obesidade Grau 2"
        else:
            return "Obesidade Grau 3"

    @property
    def classificacao_rcq(self):
        if hasattr(self.avaliado, 'sexo') and self.avaliado.sexo == 'M':
            if self.rcq < 0.90:
                return "Baixo"
            elif self.rcq <= 0.95:
                return "Moderado"
            else:
                return "Alto"
        else:
            if self.rcq < 0.80:
                return "Baixo"
            elif self.rcq <= 0.85:
                return "Moderado"
            else:
                return "Alto"

    def get_avaliacao_anterior(self):
        return Avaliacao.objects.filter(
            avaliado=self.avaliado,
            numero_avaliacao__lt=self.numero_avaliacao
        ).order_by('-numero_avaliacao').first()

    def get_comparacao_anterior(self):
        anterior = self.get_avaliacao_anterior()
        if not anterior:
            return None
        return {
            'peso': {'atual': self.peso_atual, 'anterior': anterior.peso_atual, 'diferenca': self.peso_atual - anterior.peso_atual},
            'imc': {'atual': self.imc, 'anterior': anterior.imc, 'diferenca': self.imc - anterior.imc},
            'gordura': {'atual': self.percentual_gordura, 'anterior': anterior.percentual_gordura, 'diferenca': self.percentual_gordura - anterior.percentual_gordura},
            'massa_muscular': {'atual': self.massa_muscular, 'anterior': anterior.massa_muscular, 'diferenca': self.massa_muscular - anterior.massa_muscular}
        }

    class Meta:
        ordering = ['-data_avaliacao']

    def __str__(self):
        return f"{self.avaliado} - Avaliação {self.numero_avaliacao}"


class RelatorioGerado(models.Model):
    """Modelo para armazenar relatórios PDF gerados"""
    avaliado = models.ForeignKey(
        Avaliado,
        on_delete=models.CASCADE,
        related_name='relatorios',
        verbose_name="Avaliado"
    )
    tipo_relatorio = models.CharField(
        max_length=50,
        choices=[
            ('individual', 'Avaliação Individual'),
            ('comparativo', 'Relatório Comparativo'),
            ('evolucao', 'Relatório de Evolução')
        ],
        verbose_name="Tipo de Relatório"
    )
    arquivo_pdf = models.FileField(
        upload_to='relatorios/',
        verbose_name="Arquivo PDF"
    )
    data_geracao = models.DateTimeField(auto_now_add=True, verbose_name="Data de Geração")
    
    class Meta:
        verbose_name = "Relatório Gerado"
        verbose_name_plural = "Relatórios Gerados"
        ordering = ['-data_geracao']

    def __str__(self):
        return f"{self.get_tipo_relatorio_display()} - {self.avaliado.nome}"

