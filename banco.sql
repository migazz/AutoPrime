-- ==========================================================
-- SCRIPT DE CRIAÇÃO E DUMP DE DADOS - AUTOPRIME
-- Banco de Dados: MySQL (Compatível com XAMPP/HeidiSQL)
-- ==========================================================

-- Criação do banco de dados (caso não exista)
CREATE DATABASE IF NOT EXISTS `projeto_automoveis` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `projeto_automoveis`;

-- --------------------------------------------------------
-- Tabela `usuario`
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS `usuario` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nome` varchar(100) NOT NULL,
  `email` varchar(120) NOT NULL,
  `senha_hash` varchar(255) NOT NULL,
  `nivel` varchar(20) NOT NULL DEFAULT 'admin',
  `ativo` tinyint(1) NOT NULL DEFAULT 1,
  `criado_em` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Inserindo usuário admin padrão (Senha: admin123)
-- Hash gerado via werkzeug.security.generate_password_hash (pbkdf2:sha256)
INSERT IGNORE INTO `usuario` (`id`, `nome`, `email`, `senha_hash`, `nivel`, `ativo`) VALUES
(1, 'Administrador', 'admin@autoprime.com', 'pbkdf2:sha256:600000$pEwUjBItQIf2wFDI$b0f1fa567fc3a63ec50f331facc77353b3b27b233a0166d3a81ec379201f9bb7', 'admin', 1);

-- --------------------------------------------------------
-- Tabela `configuracao`
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS `configuracao` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `chave` varchar(100) NOT NULL,
  `valor` text DEFAULT NULL,
  `descricao` varchar(255) DEFAULT NULL,
  `atualizado_em` datetime DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `chave` (`chave`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO `configuracao` (`chave`, `valor`, `descricao`) VALUES
('nome_empresa', 'AutoPrime Seminovos', 'Nome da concessionária exibido no site'),
('telefone', '(11) 3000-1234', 'Telefone de contato'),
('whatsapp', '11999991234', 'WhatsApp formatação apenas números com DDD'),
('email', 'contato@autoprime.com', 'E-mail de contato público'),
('endereco', 'Avenida Paulista, 1000 - Bela Vista', 'Endereço físico da loja'),
('cidade_uf', 'São Paulo, SP', 'Cidade e Estado'),
('horario_funcionamento', 'Seg a Sex: 08:00 às 18:00\nSábado: 08:00 às 13:00', 'Horário exibido no rodapé'),
('taxa_juros', '1.49', 'Taxa de juros (% am) para o simulador de financiamento'),
('instagram', 'https://instagram.com/autoprimeseminovos', 'Link do Instagram'),
('facebook', 'https://facebook.com/autoprimeseminovos', 'Link do Facebook'),
('iframe_maps', 'https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3657.197368595701!2d-46.65481752378907!3d-23.561339661592652!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x94ce59c8da0aa315%3A0xd59f9431f2c9776a!2sAv.%20Paulista%20-%20Bela%20Vista%2C%20S%C3%A3o%20Paulo%20-%20SP!5e0!3m2!1spt-BR!2sbr!4v1716940000000!5m2!1spt-BR!2sbr', 'Iframe do Google Maps');

-- --------------------------------------------------------
-- Tabela `veiculo`
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS `veiculo` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `titulo` varchar(200) NOT NULL,
  `tipo` varchar(50) NOT NULL DEFAULT 'carro',
  `marca` varchar(100) NOT NULL,
  `modelo` varchar(100) NOT NULL,
  `versao` varchar(150) DEFAULT NULL,
  `ano_fabricacao` int(11) DEFAULT NULL,
  `ano_modelo` int(11) DEFAULT NULL,
  `preco` decimal(10,2) NOT NULL,
  `preco_promocional` decimal(10,2) DEFAULT NULL,
  `quilometragem` int(11) NOT NULL DEFAULT 0,
  `combustivel` varchar(50) DEFAULT NULL,
  `cambio` varchar(50) DEFAULT NULL,
  `cor` varchar(50) DEFAULT NULL,
  `cor_interna` varchar(50) DEFAULT NULL,
  `numero_portas` int(11) DEFAULT NULL,
  `placa_final` varchar(2) DEFAULT NULL,
  `blindado` tinyint(1) NOT NULL DEFAULT 0,
  `opcionais` text DEFAULT NULL,
  `descricao` text DEFAULT NULL,
  `ativo` tinyint(1) NOT NULL DEFAULT 1,
  `destaque` tinyint(1) NOT NULL DEFAULT 0,
  `visualizacoes` int(11) NOT NULL DEFAULT 0,
  `criado_em` datetime DEFAULT current_timestamp(),
  `atualizado_em` datetime DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_veiculo_ativo` (`ativo`),
  KEY `idx_veiculo_tipo` (`tipo`),
  KEY `idx_veiculo_marca_modelo` (`marca`,`modelo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Inserindo 10 Veículos Iniciais de Exemplo
INSERT IGNORE INTO `veiculo` (`id`, `titulo`, `tipo`, `marca`, `modelo`, `versao`, `ano_fabricacao`, `ano_modelo`, `preco`, `preco_promocional`, `quilometragem`, `combustivel`, `cambio`, `cor`, `cor_interna`, `numero_portas`, `placa_final`, `blindado`, `opcionais`, `descricao`, `ativo`, `destaque`, `visualizacoes`) VALUES
(1, 'Fiat Argo 1.0 Flex Drive Manual', 'carro', 'Fiat', 'Argo', '1.0 Drive Flex', 2022, 2023, 62900.00, 59900.00, 25000, 'flex', 'manual', 'Branco', 'Preto', 4, '5', 0, 'Ar Condicionado,Direção Hidráulica,Vidros Elétricos,Multimídia,Alarme', 'Veículo em excelente estado de conservação, único dono, todas revisões na concessionária.', 1, 1, 142),
(2, 'Jeep Compass 2.0 T270 Longitude', 'carro', 'Jeep', 'Compass', '2.0 T270 Longitude AT6', 2023, 2023, 169900.00, NULL, 15000, 'flex', 'automatico', 'Preto', 'Preto (Couro)', 4, '9', 0, 'Ar Condicionado Digital,Direção Elétrica,Bancos em Couro,Rodas de Liga Leve,Câmera de Ré,Sensor de Estacionamento', 'SUV impecável. Câmbio automático de 6 marchas, multmídia 10 polegadas.', 1, 1, 350),
(3, 'Honda Civic 2.0 EXL Aut', 'carro', 'Honda', 'Civic', '2.0 EXL CVT', 2021, 2021, 128500.00, NULL, 48000, 'flex', 'cvt', 'Prata', 'Cinza (Couro)', 4, '2', 0, 'Ar Condicionado,Direção Elétrica,Bancos em Couro,Multimídia,Rodas de Liga Leve,Piloto Automático', 'Carro maravilhoso, sem detalhes de pintura. Pneus novos.', 1, 0, 210),
(4, 'Toyota Hilux 2.8 SRX 4x4 Diesel', 'carro', 'Toyota', 'Hilux', '2.8 SRX 4X4 CD 16V DIESEL AUT.', 2022, 2022, 285900.00, 279900.00, 39000, 'diesel', 'automatico', 'Prata', 'Preto (Couro)', 4, '0', 0, 'Tração 4x4,Direção Hidráulica,Bancos em Couro,Capota Marítima,Protetor de Caçamba', 'Camionete muito nova, usada apenas em asfalto. Tração 4x4 reduzida.', 1, 1, 89),
(5, 'Volkswagen Nivus 1.0 200 TSI Highline', 'carro', 'Volkswagen', 'Nivus', '1.0 200 TSI Highline Aut.', 2022, 2023, 119900.00, NULL, 28000, 'flex', 'automatico', 'Cinza', 'Preto/Cinza', 4, '8', 0, 'Ar Condicionado,Direção Elétrica,Sensor de Estacionamento,Painel Digital,Piloto Automático Adaptativo', 'Nivus Highline muito conservado. Painel digital Active Info Display, ACC.', 1, 0, 166),
(6, 'BMW 320i 2.0 Turbo M Sport (Blindada)', 'carro', 'BMW', '320i', '2.0 M Sport Turbo', 2021, 2022, 289000.00, NULL, 18000, 'gasolina', 'automatico', 'Branco', 'Caramelo (Couro)', 4, '1', 1, 'Ar Condicionado Dual Zone,Teto Solar (Não Funcional),Bancos em Couro com Ajuste Elétrico,Farois Full LED', 'Veículo blindado Nível III-A (Carbon). Na garantia. Interior caramelo lindo.', 1, 1, 512),
(7, 'Honda CG 160 Titan', 'moto', 'Honda', 'CG 160', 'Titan', 2023, 2023, 17500.00, NULL, 12000, 'flex', 'manual', 'Vermelho', '-', 0, '4', 0, 'Freio a Disco,Partida Elétrica', 'Moto em perfeito estado, painel blackout.', 1, 0, 85),
(8, 'Yamaha XTZ 250 Lander', 'moto', 'Yamaha', 'Lander', 'XTZ 250 ABS', 2022, 2022, 23900.00, 22900.00, 14000, 'flex', 'manual', 'Azul', '-', 0, '7', 0, 'Freio a Disco,Freio ABS', 'Lander com ABS, pronta para qualquer terreno. IPVA pago.', 1, 0, 48),
(9, 'Volvo FH 460 6x2 Globetrotter', 'caminhao', 'Volvo', 'FH 460', '6x2 Globetrotter', 2020, 2021, 545000.00, NULL, 320000, 'diesel', 'automatico', 'Branco', 'Preto', 2, '3', 0, 'Ar Condicionado,Câmbio I-Shift,Vidros Elétricos,Suspensão a Ar', 'Cavalo mecânico único dono. Plano de manutenção Volvo. Pneus bons.', 1, 0, 10),
(10, 'Focker 255 (Lancha)', 'nautico', 'Fibrafort', 'Focker', '255 C/ Injeção', 2018, 2018, 210000.00, 200000.00, 250, 'gasolina', 'manual', 'Branco/Preto', 'Branco', 0, '0', 0, 'Som,GPS,Sonar,Estofados Premium', 'Lancha Focker 255 com motor Mercury 250hp Optimax. Conjunto muito bem cuidado 250 horas originais.', 1, 1, 60);

-- --------------------------------------------------------
-- Tabela `foto_veiculo`
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS `foto_veiculo` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `veiculo_id` int(11) NOT NULL,
  `caminho` varchar(255) NOT NULL,
  `ordem` int(11) NOT NULL DEFAULT 0,
  `criada_em` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `veiculo_id` (`veiculo_id`),
  CONSTRAINT `foto_veiculo_ibfk_1` FOREIGN KEY (`veiculo_id`) REFERENCES `veiculo` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- --------------------------------------------------------
-- Tabela `contato`
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS `contato` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nome` varchar(150) NOT NULL,
  `email` varchar(120) NOT NULL,
  `telefone` varchar(20) DEFAULT NULL,
  `assunto` varchar(150) DEFAULT NULL,
  `mensagem` text NOT NULL,
  `veiculo_id` int(11) DEFAULT NULL,
  `lido` tinyint(1) NOT NULL DEFAULT 0,
  `criado_em` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `veiculo_id` (`veiculo_id`),
  CONSTRAINT `contato_ibfk_1` FOREIGN KEY (`veiculo_id`) REFERENCES `veiculo` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------
-- Tabela `pedido_veiculo`
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS `pedido_veiculo` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nome` varchar(150) NOT NULL,
  `email` varchar(120) NOT NULL,
  `telefone` varchar(20) DEFAULT NULL,
  `tipo_desejado` varchar(50) DEFAULT NULL,
  `marca_desejada` varchar(100) DEFAULT NULL,
  `modelo_desejado` varchar(100) DEFAULT NULL,
  `ano_min` int(11) DEFAULT NULL,
  `ano_max` int(11) DEFAULT NULL,
  `preco_max` decimal(10,2) DEFAULT NULL,
  `observacoes` text DEFAULT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'novo',
  `criado_em` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------
-- Tabela `simulacao_financiamento`
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS `simulacao_financiamento` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `veiculo_id` int(11) DEFAULT NULL,
  `nome` varchar(150) NOT NULL,
  `email` varchar(120) NOT NULL,
  `telefone` varchar(20) DEFAULT NULL,
  `valor_veiculo` decimal(10,2) NOT NULL,
  `entrada` decimal(10,2) NOT NULL,
  `prazo_meses` int(11) NOT NULL,
  `renda_mensal` decimal(10,2) DEFAULT NULL,
  `taxa_juros_aplicada` decimal(5,4) DEFAULT NULL,
  `parcela_estimada` decimal(10,2) DEFAULT NULL,
  `criado_em` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `veiculo_id` (`veiculo_id`),
  CONSTRAINT `simulacao_financiamento_ibfk_1` FOREIGN KEY (`veiculo_id`) REFERENCES `veiculo` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

COMMIT;
