// =========================================================================
// ADAPTADOR DE DUTO AERODINÂMICO - AR CONDICIONADO PORTÁTIL HQ 8500 (150mm)
// =========================================================================

// CONTROLE DE VISUALIZAÇÃO E EXPORTAÇÃO:
// 0 = Visualizar montagem completa
// 1 = Exportar Módulo 1: Entrada com ROSCA INTERNA para mangueira 150mm
// 2 = Exportar Módulo 2: Trecho Central Achatado (250mm x 60mm x 80mm)
// 3 = Exportar Módulo 3: Saída com ENCAIXE LISO para adaptador de janela
PECA_PARA_EXPORTAR = 0;

// 1. PARÂMETROS DO DUTO CENTRAL
altura_achatada = 60.0;     // Altura do trecho estreito (60mm)
largura_achatada = 250.0;   // Largura do trecho estreito (250mm)
comp_centro = 80.0;         // Comprimento da seção reta central (80mm)
raio_canto_oval = 25.0;     // Arredondamento lateral da seção achatada
espessura_parede = 2.4;     // Espessura da parede (2.4mm para PETG/ABS/ASA)

// 2. PARÂMETROS DA ROSCA DA MANGUEIRA (MÓDULO 1 - ENTRADA)
diam_mangueira_ext = 151.5; // Diâmetro externo da espiral da mangueira (150mm + folga)
passo_rosca = 8.0;          // Distância entre os anéis da sanfona (padrão 8mm)
prof_rosca = 1.6;           // Altura do filete da rosca
comp_bocal_mangueira = 38.0;// Profundidade do bocal rosqueado
sentido_anti_horario = true;// Padrão universal de mangueira de AC portátil

// 3. PARÂMETROS DO ADAPTADOR DE JANELA (MÓDULO 3 - SAÍDA)
// Meça o diâmetro interno do bocal redondo da sua peça de janela e ajuste abaixo:
diam_janela_interno = 150.0;// Diâmetro interno do bocal do adaptador de janela
folga_janela = 0.35;        // Folga para encaixe firme (bocal fica com 149.65mm)
comp_encaixe_janela = 35.0; // Comprimento da ponta lisa que entra no adaptador

// 4. PARÂMETROS DAS CURVAS E ENCAIXES MODULARES
comp_transicao = 160.0;     // Comprimento horizontal da curva + transição
deslocamento_z = 50.0;      // Queda/subida vertical (cota lateral de 110mm)
comp_encaixe_mod = 12.0;    // Profundidade do encaixe macho-fêmea entre módulos
folga_encaixe_mod = 0.25;   // Folga para colagem dos módulos

// Resolução da malha (use 64 para visualizar rápido e 90 para exportar o STL)
$fn = 64;
passos_loft = 40;

// =========================================================================
// MÓDULOS GEOMÉTRICOS
// =========================================================================

module perfil_hibrido(t, diam_base = 150.0, offset_r = 0) {
    s = t * t * (3 - 2 * t);
    w = diam_base + (largura_achatada - diam_base) * s + 2 * offset_r;
    h = diam_base + (altura_achatada - diam_base) * s + 2 * offset_r;
    r = (diam_base / 2) + (raio_canto_oval - (diam_base / 2)) * s + offset_r;
    r_seguro = min(r, min(w/2 - 0.01, h/2 - 0.01));
    
    hull() {
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * (w/2 - r_seguro), sy * (h/2 - r_seguro)])
                circle(r = max(0.1, r_seguro));
        }
    }
}

// Gera a rosca helicoidal para rosquear a mangueira sanfonada
module rosca_mangueira(diam_maior, passo, profundidade, altura) {
    voltas = altura / passo;
    passos_totais = ceil(voltas * 36);
    dir = sentido_anti_horario ? -1 : 1;
    raio_base = (diam_maior / 2) - profundidade;
    
    linear_extrude(height = altura, twist = dir * 360 * voltas, slices = passos_totais) {
        polygon(points = [
            for (i = [0 : 71])
                let(
                    ang = i * 5,
                    r = raio_base + profundidade * 0.5 * (1 + cos(ang))
                )
                [r * cos(ang), r * sin(ang)]
        ]);
    }
}

// Curva em S de 90° com transição gradual
module duto_curvo_transicao(direcao = -1, diam_boca = 150.0, modo = "externo") {
    for (i = [0 : passos_loft - 1]) {
        t1 = i / passos_loft;
        t2 = (i + 1) / passos_loft;
        ang1 = t1 * 90;
        ang2 = t2 * 90;
        
        x1 = comp_transicao * sin(ang1);
        z1 = direcao * deslocamento_z * (1 - cos(ang1));
        x2 = comp_transicao * sin(ang2);
        z2 = direcao * deslocamento_z * (1 - cos(ang2));
        
        off = (modo == "externo") ? 0 : -espessura_parede;
        
        hull() {
            translate([x1, 0, z1])
                rotate([0, direcao * (90 - ang1), 0])
                    linear_extrude(height = 0.01, center = true)
                        perfil_hibrido(t1, diam_boca, off);
            translate([x2, 0, z2])
                rotate([0, direcao * (90 - ang2), 0])
                    linear_extrude(height = 0.01, center = true)
                        perfil_hibrido(t2, diam_boca, off);
        }
    }
}

// MÓDULO 1: Bocal de Entrada com Rosca Interna para a Mangueira
module modulo_1_mangueira() {
    diam_ext_bocal = diam_mangueira_ext + 2 * espessura_parede;
    
    difference() {
        union() {
            // Curva de transição ajustada ao diâmetro do bocal rosqueado
            duto_curvo_transicao(-1, diam_ext_bocal, "externo");
            
            // Colarinho cilíndrico inferior para receber a mangueira
            translate([0, 0, comp_bocal_mangueira / 2])
                cylinder(h = comp_bocal_mangueira, d = diam_ext_bocal, center = true);
                
            // Flange de reforço no encaixe modular
            translate([comp_transicao + comp_encaixe_mod/2, 0, -deslocamento_z])
                rotate([0, 90, 0])
                    linear_extrude(height = comp_encaixe_mod, center = true)
                        perfil_hibrido(1, diam_ext_bocal, 1.6);
        }
        
        // Cavidade interna da curva
        duto_curvo_transicao(-1, diam_ext_bocal, "interno");
        
        // Rosca interna helicoidal na boca inferior (com chanfro de entrada)
        translate([0, 0, -0.1])
            rosca_mangueira(diam_mangueira_ext, passo_rosca, prof_rosca, comp_bocal_mangueira + 0.2);
            
        // Chanfro de 2mm na entrada da rosca para facilitar o início do rosqueamento
        translate([0, 0, comp_bocal_mangueira - 2.0])
            cylinder(h = 2.2, d1 = diam_mangueira_ext - 2*prof_rosca, d2 = diam_mangueira_ext + 1.5);
        
        // Rebaixo do encaixe fêmea na extremidade achatada
        translate([comp_transicao + comp_encaixe_mod/2 + 0.1, 0, -deslocamento_z])
            rotate([0, 90, 0])
                linear_extrude(height = comp_encaixe_mod + 0.2, center = true)
                    perfil_hibrido(1, diam_ext_bocal, -espessura_parede/2 + folga_encaixe_mod);
    }
}

// MÓDULO 2: Trecho Central Achatado (80mm) com encaixe macho nas 2 pontas
module modulo_2_central() {
    difference() {
        union() {
            rotate([0, 90, 0])
                linear_extrude(height = comp_centro, center = true)
                    perfil_hibrido(1, 150.0, 0);
            
            for (lado = [-1, 1]) {
                translate([lado * (comp_centro/2 + comp_encaixe_mod/2), 0, 0])
                    rotate([0, 90, 0])
                        linear_extrude(height = comp_encaixe_mod, center = true)
                            perfil_hibrido(1, 150.0, -espessura_parede/2);
            }
        }
        rotate([0, 90, 0])
            linear_extrude(height = comp_centro + 2*comp_encaixe_mod + 2, center = true)
                perfil_hibrido(1, 150.0, -espessura_parede);
    }
}

// MÓDULO 3: Bocal de Saída com Encaixe Liso para o Adaptador de Janela
module modulo_3_janela() {
    diam_ponta_macho = diam_janela_interno - folga_janela;
    
    difference() {
        union() {
            // Curva de transição saindo da seção achatada até o diâmetro da janela
            duto_curvo_transicao(1, diam_ponta_macho + 2 * espessura_parede, "externo");
            
            // Degrau batente + ponta lisa macho que entra no adaptador da janela
            translate([0, 0, -comp_encaixe_janela / 2])
                cylinder(h = comp_encaixe_janela, d1 = diam_ponta_macho - 0.4, d2 = diam_ponta_macho, center = true);
                
            // Flange de reforço no encaixe modular
            translate([comp_transicao + comp_encaixe_mod/2, 0, deslocamento_z])
                rotate([0, 90, 0])
                    linear_extrude(height = comp_encaixe_mod, center = true)
                        perfil_hibrido(1, 150.0, 1.6);
        }
        
        // Cavidade interna da curva
        duto_curvo_transicao(1, diam_ponta_macho + 2 * espessura_parede, "interno");
        
        // Furo interno da ponta da janela
        translate([0, 0, -comp_encaixe_janela / 2])
            cylinder(h = comp_encaixe_janela + 1.0, d = diam_ponta_macho - 2 * espessura_parede, center = true);
        
        // Rebaixo do encaixe fêmea na extremidade achatada
        translate([comp_transicao + comp_encaixe_mod/2 + 0.1, 0, deslocamento_z])
            rotate([0, 90, 0])
                linear_extrude(height = comp_encaixe_mod + 0.2, center = true)
                    perfil_hibrido(1, 150.0, -espessura_parede/2 + folga_encaixe_mod);
    }
}

// =========================================================================
// RENDERIZAÇÃO FINAL CONFORME A SELEÇÃO
// =========================================================================

if (PECA_PARA_EXPORTAR == 0) {
    color("SteelBlue")
        translate([-comp_centro/2 - comp_transicao, 0, deslocamento_z])
            modulo_1_mangueira();
            
    color("Silver")
        modulo_2_central();
        
    color("CadetBlue")
        translate([comp_centro/2 + comp_transicao, 0, -deslocamento_z])
            rotate([0, 0, 180])
                modulo_3_janela();
} 
else if (PECA_PARA_EXPORTAR == 1) {
    // Posicionado com a boca rosqueada apoiada na mesa
    rotate([180, 0, 0])
        modulo_1_mangueira();
} 
else if (PECA_PARA_EXPORTAR == 2) {
    // Posicionado na vertical (imprime sem nenhum suporte)
    rotate([0, 90, 0])
        modulo_2_central();
} 
else if (PECA_PARA_EXPORTAR == 3) {
    // Posicionado com a ponta da janela apoiada na mesa
    modulo_3_janela();
}
