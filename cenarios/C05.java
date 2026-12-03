import java.util.List;

public class C05 {
    static final class Entrada {
        final int valor;
        final boolean urgente;
        Entrada(int valor, boolean urgente) {
            if (valor < 0) throw new IllegalArgumentException("Valor negativo");
            this.valor = valor;
            this.urgente = urgente;
        }
    }

    static final class Servico {
        int calcular(Entrada entrada, String regra) {
            int resultado;
            switch (regra) {
                case "NORMAL":
                    resultado = entrada.valor + (entrada.urgente ? 10 : 0);
                    break;
                case "EXPRESSO":
                    resultado = entrada.valor * 2;
                    break;
                case "RETIRADA":
                    resultado = Math.max(0, entrada.valor - 5);
                    break;
                default:
                    throw new IllegalArgumentException("Regra desconhecida");
            }
            return resultado;
        }

        boolean disponivel(String regra) {
            return regra != null && !regra.isBlank();
        }

        String registrar(Entrada entrada, String regra) {
            if (!disponivel(regra)) {
                throw new IllegalArgumentException("Regra vazia");
            }
            return "frete: " + calcular(entrada, regra);
        }
    }

    public static void main(String[] args) {
        Servico servico = new Servico();
        List<Entrada> entradas = List.of(new Entrada(12, false),
                new Entrada(20, true));
        for (Entrada entrada : entradas) {
            System.out.println(servico.registrar(entrada, "NORMAL"));
            System.out.println(servico.registrar(entrada, "EXPRESSO"));
            System.out.println(servico.registrar(entrada, "RETIRADA"));
        }
    }
}
